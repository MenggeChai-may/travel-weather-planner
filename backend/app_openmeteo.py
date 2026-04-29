#!/usr/bin/env python3
# Open-Meteo天气API集成 - 完全免费，无需API key

from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import json
from datetime import datetime, timedelta
from urllib.parse import unquote

app = Flask(__name__)
CORS(app)  # 允许跨域请求

# Open-Meteo天气图标映射
WEATHER_CODE_MAP = {
    0: "100",  # 晴
    1: "101",  # 多云
    2: "101",  # 多云
    3: "102",  # 阴
    45: "104",  # 雾
    48: "104",  # 雾
    51: "300",  # 小毛毛雨
    53: "300",  # 中毛毛雨
    55: "301",  # 大毛毛雨
    56: "304",  # 冻毛毛雨
    57: "304",  # 冻毛毛雨
    61: "305",  # 小雨
    63: "306",  # 中雨
    65: "307",  # 大雨
    66: "304",  # 冻雨
    67: "304",  # 冻雨
    71: "400",  # 小雪
    73: "401",  # 中雪
    75: "402",  # 大雪
    77: "403",  # 雪粒
    80: "300",  # 小阵雨
    81: "305",  # 中阵雨
    82: "307",  # 强阵雨
    85: "404",  # 小阵雪
    86: "405",  # 大阵雪
    95: "302",  # 雷暴
    96: "302",  # 雷暴伴小冰雹
    99: "303",  # 雷暴伴大冰雹
}

# 主要城市坐标
CITY_COORDINATES = {
    "北京": (39.9042, 116.4074),
    "上海": (31.2304, 121.4737),
    "广州": (23.1291, 113.2644),
    "深圳": (22.5431, 114.0579),
    "杭州": (30.2741, 120.1551),
    "成都": (30.5728, 104.0668),
    "南京": (32.0603, 118.7969),
    "武汉": (30.5928, 114.3055),
    "西安": (34.3416, 108.9398),
    "重庆": (29.4316, 106.9123),
}

# 模拟天气数据（当真实API不可用时使用）
MOCK_WEATHER_DATA = {
    "北京": {
        "daily": [
            {"date": "2026-04-28", "tempMax": "22", "tempMin": "12", "iconDay": "100", "pop": "20"},
            {"date": "2026-04-29", "tempMax": "23", "tempMin": "13", "iconDay": "101", "pop": "30"},
            {"date": "2026-04-30", "tempMax": "24", "tempMin": "14", "iconDay": "100", "pop": "20"},
            {"date": "2026-05-01", "tempMax": "25", "tempMin": "15", "iconDay": "101", "pop": "40"},
            {"date": "2026-05-02", "tempMax": "23", "tempMin": "14", "iconDay": "102", "pop": "50"},
            {"date": "2026-05-03", "tempMax": "22", "tempMin": "13", "iconDay": "100", "pop": "20"},
            {"date": "2026-05-04", "tempMax": "24", "tempMin": "14", "iconDay": "101", "pop": "30"}
        ]
    },
    "上海": {
        "daily": [
            {"date": "2026-04-28", "tempMax": "22", "tempMin": "13", "iconDay": "305", "pop": "85"},
            {"date": "2026-04-29", "tempMax": "21", "tempMin": "12", "iconDay": "300", "pop": "70"},
            {"date": "2026-04-30", "tempMax": "24", "tempMin": "15", "iconDay": "100", "pop": "20"},
            {"date": "2026-05-01", "tempMax": "26", "tempMin": "17", "iconDay": "101", "pop": "30"},
            {"date": "2026-05-02", "tempMax": "25", "tempMin": "16", "iconDay": "102", "pop": "40"},
            {"date": "2026-05-03", "tempMax": "27", "tempMin": "18", "iconDay": "100", "pop": "20"},
            {"date": "2026-05-04", "tempMax": "28", "tempMin": "19", "iconDay": "101", "pop": "30"}
        ]
    },
    "广州": {
        "daily": [
            {"date": "2026-04-28", "tempMax": "30", "tempMin": "22", "iconDay": "101", "pop": "40"},
            {"date": "2026-04-29", "tempMax": "31", "tempMin": "23", "iconDay": "102", "pop": "50"},
            {"date": "2026-04-30", "tempMax": "30", "tempMin": "22", "iconDay": "100", "pop": "20"},
            {"date": "2026-05-01", "tempMax": "29", "tempMin": "21", "iconDay": "300", "pop": "60"},
            {"date": "2026-05-02", "tempMax": "28", "tempMin": "20", "iconDay": "305", "pop": "70"},
            {"date": "2026-05-03", "tempMax": "30", "tempMin": "22", "iconDay": "101", "pop": "30"},
            {"date": "2026-05-04", "tempMax": "31", "tempMin": "23", "iconDay": "100", "pop": "20"}
        ]
    },
    "深圳": {
        "daily": [
            {"date": "2026-04-28", "tempMax": "29", "tempMin": "22", "iconDay": "101", "pop": "35"},
            {"date": "2026-04-29", "tempMax": "30", "tempMin": "23", "iconDay": "102", "pop": "45"},
            {"date": "2026-04-30", "tempMax": "29", "tempMin": "22", "iconDay": "100", "pop": "20"},
            {"date": "2026-05-01", "tempMax": "28", "tempMin": "21", "iconDay": "300", "pop": "55"},
            {"date": "2026-05-02", "tempMax": "27", "tempMin": "20", "iconDay": "305", "pop": "65"},
            {"date": "2026-05-03", "tempMax": "29", "tempMin": "22", "iconDay": "101", "pop": "30"},
            {"date": "2026-05-04", "tempMax": "30", "tempMin": "23", "iconDay": "100", "pop": "20"}
        ]
    },
    "杭州": {
        "daily": [
            {"date": "2026-04-28", "tempMax": "23", "tempMin": "14", "iconDay": "101", "pop": "40"},
            {"date": "2026-04-29", "tempMax": "24", "tempMin": "15", "iconDay": "102", "pop": "50"},
            {"date": "2026-04-30", "tempMax": "23", "tempMin": "14", "iconDay": "100", "pop": "20"},
            {"date": "2026-05-01", "tempMax": "22", "tempMin": "13", "iconDay": "300", "pop": "60"},
            {"date": "2026-05-02", "tempMax": "21", "tempMin": "12", "iconDay": "305", "pop": "70"},
            {"date": "2026-05-03", "tempMax": "23", "tempMin": "14", "iconDay": "101", "pop": "30"},
            {"date": "2026-05-04", "tempMax": "24", "tempMin": "15", "iconDay": "100", "pop": "20"}
        ]
    },
    "成都": {
        "daily": [
            {"date": "2026-04-28", "tempMax": "21", "tempMin": "12", "iconDay": "200", "pop": "50"},
            {"date": "2026-04-29", "tempMax": "23", "tempMin": "14", "iconDay": "201", "pop": "60"},
            {"date": "2026-04-30", "tempMax": "20", "tempMin": "12", "iconDay": "202", "pop": "70"},
            {"date": "2026-05-01", "tempMax": "19", "tempMin": "11", "iconDay": "300", "pop": "80"},
            {"date": "2026-05-02", "tempMax": "22", "tempMin": "13", "iconDay": "200", "pop": "50"},
            {"date": "2026-05-03", "tempMax": "24", "tempMin": "14", "iconDay": "201", "pop": "40"},
            {"date": "2026-05-04", "tempMax": "21", "tempMin": "12", "iconDay": "100", "pop": "20"}
        ]
    }
}

def get_weather_from_openmeteo(location):
    """从Open-Meteo API获取真实天气数据 - 完全免费！"""
    try:
        print(f"🌐 开始获取Open-Meteo数据: '{location}'")
        print(f"🌐 location类型: {type(location)}, repr: {repr(location)}")
        
        # 获取城市坐标
        coords = None
        
        print(f"🌐 检查城市列表: {list(CITY_COORDINATES.keys())}")
        
        for city_name, (lat, lon) in CITY_COORDINATES.items():
            print(f"🌐 检查: '{city_name}' in '{location}' = {city_name in location}, '{location}' in '{city_name}' = {location in city_name}")
            if city_name in location or location in city_name:
                coords = (lat, lon)
                print(f"✅ 找到城市坐标: {city_name} -> ({lat}, {lon})")
                break
        
        if not coords:
            print(f"❌ 未找到城市坐标: '{location}'")
            return None
        
        latitude, longitude = coords
        
        # 调用Open-Meteo API
        url = "https://api.open-meteo.com/v1/forecast"
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "daily": ["weather_code", "temperature_2m_max", "temperature_2m_min", "precipitation_probability_max"],
            "timezone": "Asia/Shanghai",
            "forecast_days": 7
        }
        
        print(f"📡 调用API: {url}")
        response = requests.get(url, params=params, timeout=10)
        print(f"📡 API响应状态: {response.status_code}")
        
        data = response.json()
        
        if "daily" not in data:
            print(f"❌ API响应中没有daily数据: {data.keys()}")
            return None
        
        print(f"✅ 获取到真实天气数据")
        
        # 转换格式
        daily_data = []
        for i in range(7):
            date_str = data["daily"]["time"][i]
            weather_code = data["daily"]["weather_code"][i]
            temp_max = round(data["daily"]["temperature_2m_max"][i])
            temp_min = round(data["daily"]["temperature_2m_min"][i])
            pop = data["daily"]["precipitation_probability_max"][i]
            
            # 映射天气代码
            icon_day = WEATHER_CODE_MAP.get(weather_code, "100")
            
            daily_data.append({
                "date": date_str,
                "tempMax": str(temp_max),
                "tempMin": str(temp_min),
                "iconDay": icon_day,
                "pop": str(pop)
            })
        
        return daily_data
        
    except Exception as e:
        print(f"❌ Open-Meteo API请求失败: {e}")
        import traceback
        traceback.print_exc()
        return None

@app.route('/api/weather/7d', methods=['GET'])
def get_weather_7d():
    location = request.args.get('location', '')
    
    if not location:
        return jsonify({"code": "400", "message": "缺少location参数"}), 400
    
    # URL解码并标准化城市名称
    print(f"🎯 原始location: {repr(location)}")
    
    # 处理可能的编码问题 - 尝试多种解码方式
    try:
        # 如果是latin-1编码的UTF-8字节，先尝试latin-1解码再UTF-8编码
        if isinstance(location, str) and any(ord(c) > 127 for c in location):
            try:
                # 尝试将乱码的latin-1字符串重新编码为bytes再UTF-8解码
                location = location.encode('latin-1').decode('utf-8')
                print(f"🎯 latin-1转UTF-8后: {repr(location)}")
            except:
                pass
        # 标准URL解码
        location = unquote(location).strip()
        print(f"🎯 URL解码后: {repr(location)}")
    except Exception as e:
        print(f"⚠️ 解码出错: {e}")
    
    print(f"🎯 收到天气请求: '{location}'")
    
    # 优先尝试Open-Meteo免费API
    openmeteo_data = get_weather_from_openmeteo(location)
    if openmeteo_data:
        print("✅ 返回Open-Meteo真实天气数据")
        return jsonify({
            "code": "200",
            "message": "success",
            "daily": openmeteo_data,
            "data_source": "openmeteo_api"
        })
    
    # 获取模拟天气数据
    if location in MOCK_WEATHER_DATA:
        print("✅ 返回模拟数据")
        data = MOCK_WEATHER_DATA[location]
        return jsonify({
            "code": "200",
            "message": "success",
            "daily": data["daily"],
            "data_source": "mock_data"
        })
    else:
        # 对于未知城市，返回默认数据
        print("⚠️ 返回默认数据")
        return jsonify({
            "code": "200",
            "message": "success",
            "daily": [
                {"date": "2026-04-28", "tempMax": "25", "tempMin": "15", "iconDay": "100", "pop": "30"},
                {"date": "2026-04-29", "tempMax": "26", "tempMin": "16", "iconDay": "101", "pop": "40"},
                {"date": "2026-04-30", "tempMax": "27", "tempMin": "17", "iconDay": "102", "pop": "50"},
                {"date": "2026-05-01", "tempMax": "28", "tempMin": "18", "iconDay": "100", "pop": "20"},
                {"date": "2026-05-02", "tempMax": "25", "tempMin": "15", "iconDay": "300", "pop": "70"},
                {"date": "2026-05-03", "tempMax": "24", "tempMin": "14", "iconDay": "305", "pop": "80"},
                {"date": "2026-05-04", "tempMax": "26", "tempMin": "16", "iconDay": "100", "pop": "30"}
            ],
            "data_source": "default_data"
        })

@app.route('/api/city/lookup', methods=['GET'])
def lookup_city():
    location = request.args.get('location', '')
    if not location:
        return jsonify({"code": "400", "message": "缺少location参数"}), 400
    
    # 处理可能的编码问题
    try:
        if isinstance(location, str) and any(ord(c) > 127 for c in location):
            try:
                location = location.encode('latin-1').decode('utf-8')
            except:
                pass
        location = unquote(location).strip()
    except:
        pass
    
    print(f"🔍 城市查找请求: {location}")
    
    results = []
    
    for city_name, (lat, lon) in CITY_COORDINATES.items():
        if location in city_name or city_name in location:
            results.append({
                "name": city_name,
                "lat": lat,
                "lon": lon
            })
            print(f"✅ 找到匹配城市: {city_name}")
    
    return jsonify({"code": "200", "location": results})

@app.route('/api/status', methods=['GET'])
def get_status():
    return jsonify({
        "status": "ok",
        "use_real_api": True,
        "api_provider": "Open-Meteo",
        "data_source": "openmeteo_api"
    })

if __name__ == '__main__':
    print("=" * 60)
    print("🌤️ 天气API服务启动 (Open-Meteo免费版)")
    print("=" * 60)
    print("📡 真实API模式: 启用 (Open-Meteo)")
    print("🆓 API密钥: 无需API密钥，完全免费！")
    print("🌆 支持城市: " + ", ".join(CITY_COORDINATES.keys()))
    print("=" * 60)
    
    app.run(host='0.0.0.0', port=5001, debug=True)
