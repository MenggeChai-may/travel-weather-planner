#!/usr/bin/env python3
"""
可靠的天气API服务 - 生产环境版本
特点：
- 使用ReliableAPIClient进行API调用（带重试、缓存、监控）
- 严格禁止mock数据返回给用户
- 超时/错误时返回清晰的错误信息
- 提供API性能监控端点
- 每次查询后自动清空缓存，确保数据新鲜度
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime
from urllib.parse import unquote
import os
import sys

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from api_client import api_client, APISource

app = Flask(__name__)
CORS(app)

# Open-Meteo天气图标映射
WEATHER_CODE_MAP = {
    0: "100", 1: "101", 2: "101", 3: "102",
    45: "104", 48: "104", 51: "300", 53: "300",
    55: "301", 56: "304", 57: "304", 61: "305",
    63: "306", 65: "307", 66: "304", 67: "304",
    71: "400", 73: "401", 75: "402", 77: "403",
    80: "300", 81: "305", 82: "307", 85: "404",
    86: "405", 95: "302", 96: "302", 99: "303",
}

# 导入城市数据
from cities_data import CITY_COORDINATES, get_city_coordinates, search_cities, get_all_cities
from districts_coordinates import DISTRICT_COORDINATES, get_district_coordinates, search_districts


def decode_location(location: str) -> str:
    """解码城市名称（处理各种编码问题）"""
    try:
        # 如果是latin-1编码的UTF-8字节
        if isinstance(location, str) and any(ord(c) > 127 for c in location):
            try:
                location = location.encode('latin-1').decode('utf-8')
            except:
                pass
        # 标准URL解码
        location = unquote(location).strip()
    except:
        pass
    return location


def find_city_coordinates(location: str):
    """查找城市或区县坐标"""
    # 首先搜索城市级别（精确匹配）
    coords = get_city_coordinates(location)
    if coords:
        return coords
    
    # 如果城市级别未找到，尝试去掉"市"字再搜索
    # 处理如"南京市"->"南京"，"上海市"->"上海"
    if location.endswith('市') and len(location) > 1:
        city_without_suffix = location[:-1]
        coords = get_city_coordinates(city_without_suffix)
        if coords:
            return coords
    
    # 如果城市级别仍未找到，搜索区县级别
    return get_district_coordinates(location)


def transform_weather_data(openmeteo_data: dict) -> list:
    """转换Open-Meteo数据为标准格式"""
    daily = openmeteo_data.get("daily", {})
    days = len(daily.get("time", []))
    
    result = []
    for i in range(days):
        weather_code = daily["weather_code"][i]
        result.append({
            "date": daily["time"][i],
            "tempMax": str(round(daily["temperature_2m_max"][i])),
            "tempMin": str(round(daily["temperature_2m_min"][i])),
            "iconDay": WEATHER_CODE_MAP.get(weather_code, "100"),
            "pop": str(daily["precipitation_probability_max"][i])
        })
    return result


@app.route('/api/weather/7d', methods=['GET'])
def get_weather_7d():
    """
    获取7天天气预报
    严格返回真实API数据，超时或错误时返回清晰的错误信息
    查询成功后自动清空缓存，确保下次查询获取最新数据
    """
    location = request.args.get('location', '')
    
    if not location:
        return jsonify({
            "code": "400",
            "message": "缺少location参数",
            "data": None,
            "data_source": "error"
        }), 400
    
    # 解码城市名称
    location = decode_location(location)
    
    # 获取城市坐标
    coords = find_city_coordinates(location)
    if not coords:
        return jsonify({
            "code": "404",
            "message": f"未找到城市: {location}",
            "data": None,
            "data_source": "error"
        }), 404
    
    latitude, longitude = coords
    
    # 使用ReliableAPIClient调用Open-Meteo API
    # 禁用缓存，确保每次获取最新数据
    result = api_client.get(
        url="https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": latitude,
            "longitude": longitude,
            "daily": ["weather_code", "temperature_2m_max", "temperature_2m_min", "precipitation_probability_max"],
            "timezone": "Asia/Shanghai",
            "forecast_days": 7
        },
        use_cache=False,  # 禁用缓存，确保数据新鲜度
        cache_ttl=0
    )
    
    # 处理结果
    if result["success"]:
        # 成功获取真实数据
        weather_data = transform_weather_data(result["data"])
        
        # 查询成功后立即清空缓存，确保下次查询获取最新数据
        api_client.clear_cache()
        
        return jsonify({
            "code": "200",
            "message": "success",
            "data": {"daily": weather_data},
            "data_source": result["data_source"],
            "cached": False,  # 明确标识非缓存数据
            "cache_cleared": True,  # 标识缓存已清空
            "timestamp": datetime.now().isoformat()  # 添加时间戳
        })
    else:
        # API调用失败（超时或其他错误）
        # 失败时也清空缓存，避免脏数据
        api_client.clear_cache()
        
        if result["timeout"]:
            return jsonify({
                "code": "504",
                "message": "天气数据获取超时，请稍后重试",
                "data": None,
                "data_source": "timeout",
                "retry_after": 5,  # 建议5秒后重试
                "cache_cleared": True
            }), 504
        else:
            return jsonify({
                "code": "503",
                "message": f"天气服务暂时不可用: {result['error']}",
                "data": None,
                "data_source": "error",
                "cache_cleared": True
            }), 503


@app.route('/api/weather/7d-with-cache', methods=['GET'])
def get_weather_7d_with_cache():
    """
    获取7天天气预报（带缓存版本）
    仅在内部使用或特定场景下使用
    """
    location = request.args.get('location', '')
    
    if not location:
        return jsonify({
            "code": "400",
            "message": "缺少location参数",
            "data": None,
            "data_source": "error"
        }), 400
    
    location = decode_location(location)
    coords = get_city_coordinates(location)
    
    if not coords:
        return jsonify({
            "code": "404",
            "message": f"未找到城市: {location}",
            "data": None,
            "data_source": "error"
        }), 404
    
    latitude, longitude = coords
    
    result = api_client.get(
        url="https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": latitude,
            "longitude": longitude,
            "daily": ["weather_code", "temperature_2m_max", "temperature_2m_min", "precipitation_probability_max"],
            "timezone": "Asia/Shanghai",
            "forecast_days": 7
        },
        use_cache=True,
        cache_ttl=600
    )
    
    if result["success"]:
        weather_data = transform_weather_data(result["data"])
        return jsonify({
            "code": "200",
            "message": "success",
            "data": {"daily": weather_data},
            "data_source": result["data_source"],
            "cached": result["data_source"] == APISource.CACHE.value,
            "timestamp": datetime.now().isoformat()
        })
    else:
        if result["timeout"]:
            return jsonify({
                "code": "504",
                "message": "天气数据获取超时，请稍后重试",
                "data": None,
                "data_source": "timeout",
                "retry_after": 5
            }), 504
        else:
            return jsonify({
                "code": "503",
                "message": f"天气服务暂时不可用: {result['error']}",
                "data": None,
                "data_source": "error"
            }), 503


@app.route('/api/city/lookup', methods=['GET'])
def lookup_city():
    """查找城市"""
    location = request.args.get('location', '')
    
    if not location:
        return jsonify({
            "code": "400",
            "message": "缺少location参数",
            "location": []
        }), 400
    
    location = decode_location(location)
    
    # 使用新的搜索函数
    results = search_cities(location)
    
    return jsonify({
        "code": "200",
        "location": results
    })


@app.route('/api/cities/all', methods=['GET'])
def get_all_cities_endpoint():
    """获取所有城市列表"""
    return jsonify({
        "code": "200",
        "cities": get_all_cities(),
        "total": len(CITY_COORDINATES)
    })


@app.route('/api/status', methods=['GET'])
def get_status():
    """获取服务状态"""
    metrics = api_client.get_metrics_summary()
    cache_stats = api_client.cache.get_stats() if api_client.cache else {}
    
    return jsonify({
        "status": "ok",
        "api_provider": "Open-Meteo",
        "version": "2.1.0",
        "features": {
            "retry_mechanism": True,
            "caching": True,
            "auto_cache_clear": True,  # 新增功能标识
            "metrics": True
        },
        "cache_policy": {
            "auto_clear_after_query": True,  # 自动清空策略
            "fresh_data_per_query": True     # 每次查询获取新鲜数据
        },
        "metrics": metrics,
        "cache": cache_stats
    })


@app.route('/api/metrics', methods=['GET'])
def get_metrics():
    """获取详细的API指标"""
    window = request.args.get('window', 60, type=int)  # 默认60分钟
    count = request.args.get('count', 10, type=int)   # 最近请求数
    
    return jsonify({
        "code": "200",
        "summary": api_client.get_metrics_summary(window),
        "recent_requests": api_client.get_recent_requests(count),
        "cache_stats": api_client.cache.get_stats() if api_client.cache else {}
    })


@app.route('/api/clear-cache', methods=['POST'])
def clear_cache():
    """手动清空缓存"""
    api_client.clear_cache()
    return jsonify({
        "code": "200",
        "message": "缓存已清空",
        "timestamp": datetime.now().isoformat()
    })


@app.route('/api/cache-policy', methods=['GET'])
def get_cache_policy():
    """获取缓存策略说明"""
    return jsonify({
        "code": "200",
        "policy": {
            "description": "每次查询后自动清空缓存，确保数据新鲜度",
            "auto_clear_after_query": True,
            "default_cache_ttl": 0,  # 默认不缓存
            "fresh_data_guarantee": True
        },
        "recommendations": [
            "每次查询都会获取最新的天气数据",
            "查询成功后缓存会被立即清空",
            "如需查看缓存版本，请使用 /api/weather/7d-with-cache 端点"
        ]
    })


# Vercel Serverless 适配
# 导出 app 实例供 Vercel 使用
# 本地开发时使用 __main__ 启动
if __name__ == '__main__':
    print("=" * 60)
    print("🌤️ 可靠天气API服务启动 (生产环境)")
    print("=" * 60)
    print("📡 API提供商: Open-Meteo")
    print("🔄 重试机制: 启用 (最多3次)")
    print("💾 缓存策略: 查询后自动清空")
    print("📊 性能监控: 启用")
    print("🚫 Mock数据: 严格禁用")
    print("✅ 数据新鲜度: 每次查询获取最新数据")
    print("=" * 60)
    
    app.run(host='0.0.0.0', port=5001, debug=False)
