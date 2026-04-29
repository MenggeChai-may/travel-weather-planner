#!/usr/bin/env python3
# 真实天气API集成版本 - 可连接和风天气API

from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import json
import os

app = Flask(__name__)
CORS(app)  # 允许跨域请求

# 和风天气API配置 - 需要从环境变量或配置文件获取
# 注册地址：https://dev.qweather.com/
HEFENG_API_KEY = os.environ.get("HEFENG_API_KEY", "3b23528096d347b9ade4a0db934c8d24")
USE_REAL_API = True  # 设置为True以使用真实API

# 和风天气图标映射到系统代码
ICON_MAP = {
    "100": "100",  # 晴
    "101": "101",  # 多云
    "102": "102",  # 少云
    "103": "101",  # 晴间多云
    "104": "101",  # 阴
    "300": "300",  # 阵雨
    "301": "301",  # 强阵雨
    "302": "301",  # 雷阵雨
    "303": "302",  # 雷阵雨伴有冰雹
    "304": "302",  # 雨夹雪
    "305": "305",  # 小雨
    "306": "306",  # 中雨
    "307": "307",  # 大雨
    "308": "308",  # 极端降雨
    "309": "309",  # 小雨
    "310": "310",  # 中雨
    "311": "311",  # 大雨
    "312": "312",  # 暴雨
    "313": "313",  # 大暴雨
    "314": "314",  # 小雨
    "315": "315",  # 中雨
    "316": "316",  # 大雨
    "317": "317",  # 暴雨
    "318": "318",  # 大暴雨
    "399": "399",  # 雨
}

# 模拟天气数据（当真实API不可用时使用）
MOCK_WEATHER_DATA = {
    "北京": {
        "daily": [
            {"date": "2026-04-28", "tempMax": "22", "tempMin": "12", "iconDay": "100", "pop": "20"},
            {"date": "2026-04-29", "tempMax": "24", "tempMin": "14", "iconDay": "101", "pop": "30"},
            {"date": "2026-04-30", "tempMax": "26", "tempMin": "16", "iconDay": "102", "pop": "40"},
            {"date": "2026-05-01", "tempMax": "28", "tempMin": "18", "iconDay": "100", "pop": "10"},
            {"date": "2026-05-02", "tempMax": "25", "tempMin": "15", "iconDay": "300", "pop": "70"},
            {"date": "2026-05-03", "tempMax": "23", "tempMin": "13", "iconDay": "301", "pop": "80"},
            {"date": "2026-05-04", "tempMax": "26", "tempMin": "14", "iconDay": "100", "pop": "10"}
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
            {"date": "2026-04-28", "tempMax": "30", "tempMin": "22", "iconDay": "102", "pop": "60"},
            {"date": "2026-04-29", "tempMax": "31", "tempMin": "23", "iconDay": "300", "pop": "80"},
            {"date": "2026-04-30", "tempMax": "29", "tempMin": "22", "iconDay": "301", "pop": "70"},
            {"date": "2026-05-01", "tempMax": "30", "tempMin": "23", "iconDay": "101", "pop": "50"},
            {"date": "2026-05-02", "tempMax": "32", "tempMin": "24", "iconDay": "100", "pop": "30"},
            {"date": "2026-05-03", "tempMax": "33", "tempMin": "25", "iconDay": "102", "pop": "40"},
            {"date": "2026-05-04", "tempMax": "31", "tempMin": "23", "iconDay": "300", "pop": "70"}
        ]
    },
    "深圳": {
        "daily": [
            {"date": "2026-04-28", "tempMax": "29", "tempMin": "22", "iconDay": "101", "pop": "50"},
            {"date": "2026-04-29", "tempMax": "30", "tempMin": "23", "iconDay": "300", "pop": "70"},
            {"date": "2026-04-30", "tempMax": "28", "tempMin": "22", "iconDay": "301", "pop": "80"},
            {"date": "2026-05-01", "tempMax": "29", "tempMin": "23", "iconDay": "102", "pop": "60"},
            {"date": "2026-05-02", "tempMax": "31", "tempMin": "24", "iconDay": "100", "pop": "30"},
            {"date": "2026-05-03", "tempMax": "32", "tempMin": "25", "iconDay": "101", "pop": "40"},
            {"date": "2026-05-04", "tempMax": "30", "tempMin": "23", "iconDay": "300", "pop": "60"}
        ]
    },
    "杭州": {
        "daily": [
            {"date": "2026-04-28", "tempMax": "23", "tempMin": "14", "iconDay": "100", "pop": "20"},
            {"date": "2026-04-29", "tempMax": "25", "tempMin": "16", "iconDay": "101", "pop": "30"},
            {"date": "2026-04-30", "tempMax": "27", "tempMin": "18", "iconDay": "102", "pop": "40"},
            {"date": "2026-05-01", "tempMax": "24", "tempMin": "16", "iconDay": "300", "pop": "70"},
            {"date": "2026-05-02", "tempMax": "22", "tempMin": "14", "iconDay": "301", "pop": "80"},
            {"date": "2026-05-03", "tempMax": "24", "tempMin": "15", "iconDay": "100", "pop": "20"},
            {"date": "2026-05-04", "tempMax": "26", "tempMin": "17", "iconDay": "101", "pop": "30"}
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

def get_real_weather_from_hefeng(location):
    """从和风天气API获取真实天气数据"""
    print(f"\n🔍 [和风天气调试] 开始处理请求: {location}")
    print(f"🔑 [和风天气调试] API Key: {HEFENG_API_KEY[:8]}...")
    
    try:
        # 第一步：城市查找
        print(f"📡 [和风天气调试] 第一步: 城市查找")
        city_url = "https://geoapi.qweather.com/v2/city/lookup"
        print(f"   请求URL: {city_url}")
        
        city_response = requests.get(
            city_url,
            params={
                "location": location,
                "key": HEFENG_API_KEY
            },
            timeout=10
        )
        
        print(f"   响应状态码: {city_response.status_code}")
        print(f"   响应头: {dict(city_response.headers)}")
        
        try:
            city_data = city_response.json()
            print(f"   响应内容: {json.dumps(city_data, ensure_ascii=False)[:500]}")
        except Exception as e:
            print(f"   ⚠️ JSON解析失败: {e}")
            print(f"   原始响应: {city_response.text}")
            return None
        
        if city_data.get("code") != "200" or not city_data.get("location"):
            print(f"   ❌ 城市查找失败，返回码: {city_data.get('code')}")
            return None
        
        city_id = city_data["location"][0]["id"]
        city_name = city_data["location"][0]["name"]
        print(f"   ✅ 找到城市: {city_name} (ID: {city_id})")
        
        # 第二步：尝试多个API端点获取7天天气预报
        api_endpoints = [
            "https://api.qweather.com/v7/weather/7d",
            "https://devapi.qweather.com/v7/weather/7d",
        ]
        
        weather_data = None
        for endpoint in api_endpoints:
            print(f"\n📡 [和风天气调试] 尝试API端点: {endpoint}")
            try:
                weather_response = requests.get(
                    endpoint,
                    params={
                        "location": city_id,
                        "key": HEFENG_API_KEY
                    },
                    timeout=10
                )
                
                print(f"   响应状态码: {weather_response.status_code}")
                print(f"   响应头: {dict(weather_response.headers)}")
                
                try:
                    weather_data = weather_response.json()
                    print(f"   响应内容: {json.dumps(weather_data, ensure_ascii=False)[:800]}")
                    
                    if weather_data.get("code") == "200" and weather_data.get("daily"):
                        print(f"   ✅ API端点 {endpoint} 调用成功！")
                        break
                    else:
                        print(f"   ⚠️ API返回异常: {weather_data.get('code')}")
                        weather_data = None
                        
                except Exception as e:
                    print(f"   ⚠️ JSON解析失败: {e}")
                    print(f"   原始响应: {weather_response.text}")
                    
            except Exception as e:
                print(f"   ⚠️ 请求失败: {e}")
                import traceback
                traceback.print_exc()
        
        if not weather_data:
            print(f"\n❌ [和风天气调试] 所有API端点都失败了")
            return None
        
        # 转换格式
        daily_data = []
        for day in weather_data["daily"]:
            daily_data.append({
                "date": day["fxDate"],
                "tempMax": day["tempMax"],
                "tempMin": day["tempMin"],
                "iconDay": ICON_MAP.get(day["iconDay"], day["iconDay"]),
                "pop": day["pop"] if "pop" in day else "0"
            })
        
        print(f"\n✅ [和风天气调试] 成功获取 {len(daily_data)} 天天气数据")
        
        return daily_data
        
    except Exception as e:
        print(f"API请求失败: {e}")
        return None

@app.route('/api/weather/7d', methods=['GET'])
def get_weather_7d():
    location = request.args.get('location', '')
    
    if not location:
        return jsonify({"code": "400", "message": "缺少location参数"}), 400
    
    # 标准化城市名称
    location = location.strip()
    
    print(f"🎯 收到天气请求: {location}")
    print(f"  - 使用真实API: {USE_REAL_API}")
    
    # 优先尝试真实API
    if USE_REAL_API and HEFENG_API_KEY:
        real_data = get_real_weather_from_hefeng(location)
        if real_data:
            print("✅ 返回真实天气数据")
            return jsonify({
                "code": "200",
                "message": "success",
                "daily": real_data,
                "data_source": "hefeng_api"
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
                {"date": "2026-05-03", "tempMax": "24", "tempMin": "14", "iconDay": "301", "pop": "80"},
                {"date": "2026-05-04", "tempMax": "26", "tempMin": "16", "iconDay": "100", "pop": "30"}
            ],
            "data_source": "default_data"
        })

@app.route('/api/city/lookup', methods=['GET'])
def lookup_city():
    location = request.args.get('location', '')
    
    if not location:
        return jsonify({"code": "400", "message": "缺少location参数"}), 400
    
    # 返回模拟的城市信息
    city_info = {
        "北京": {"id": "101010100", "name": "北京"},
        "上海": {"id": "101020100", "name": "上海"},
        "广州": {"id": "101280101", "name": "广州"},
        "深圳": {"id": "101280601", "name": "深圳"},
        "杭州": {"id": "101210101", "name": "杭州"},
        "成都": {"id": "101270101", "name": "成都"}
    }
    
    if location in city_info:
        return jsonify({
            "code": "200",
            "message": "success",
            "location": [city_info[location]]
        })
    else:
        # 对于未知城市，返回默认信息
        return jsonify({
            "code": "200",
            "message": "success",
            "location": [{"id": "101010100", "name": location}]
        })

@app.route('/api/status', methods=['GET'])
def get_api_status():
    """API状态检查"""
    return jsonify({
        "status": "ok",
        "use_real_api": USE_REAL_API,
        "has_api_key": bool(HEFENG_API_KEY),
        "mock_cities": list(MOCK_WEATHER_DATA.keys())
    })

if __name__ == '__main__':
    print("=" * 60)
    print("🌤️ 天气API服务启动")
    print("=" * 60)
    print(f"📡 真实API模式: {'启用' if USE_REAL_API else '禁用'}")
    print(f"🔑 API密钥配置: {'已配置' if HEFENG_API_KEY else '未配置'}")
    print(f"🌆 支持城市: {', '.join(MOCK_WEATHER_DATA.keys())}")
    print("=" * 60)
    
    app.run(host='0.0.0.0', port=5000, debug=True)
