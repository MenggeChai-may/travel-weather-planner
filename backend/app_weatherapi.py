#!/usr/bin/env python3
# WeatherAPI.com 集成版本 - 高质量免费天气API

from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import json
import os
from datetime import datetime

app = Flask(__name__)
CORS(app)  # 允许跨域请求

# WeatherAPI.com 配置
# 注册地址: https://www.weatherapi.com/
WEATHER_API_KEY = os.environ.get("WEATHER_API_KEY", "")
USE_REAL_API = False  # 设置为True以使用真实API

# 天气代码映射到系统代码
WEATHER_CONDITION_MAP = {
    # 晴天
    1000: "100",  # Sunny
    1003: "101",  # Partly cloudy
    1006: "101",  # Cloudy
    1009: "104",  # Overcast
    
    # 雨天
    1063: "300",  # Patchy rain possible
    1087: "302",  # Thundery outbreaks possible
    1180: "305",  # Patchy light rain
    1183: "305",  # Light rain
    1186: "306",  # Moderate rain at times
    1189: "306",  # Moderate rain
    1192: "307",  # Heavy rain at times
    1195: "307",  # Heavy rain
    1198: "305",  # Light freezing rain
    1201: "306",  # Moderate or heavy freezing rain
    1240: "300",  # Light rain shower
    1243: "306",  # Moderate or heavy rain shower
    1246: "307",  # Torrential rain shower
    
    # 雷暴
    1273: "302",  # Patchy light rain with thunder
    1276: "303",  # Moderate or heavy rain with thunder
    1279: "302",  # Patchy light snow with thunder
    1282: "303",  # Moderate or heavy snow with thunder
    
    # 雪天
    1066: "400",  # Patchy snow possible
    1069: "304",  # Patchy sleet possible
    1072: "304",  # Patchy freezing drizzle possible
    1114: "401",  # Blowing snow
    1117: "402",  # Blizzard
    1147: "104",  # Freezing fog
    1150: "400",  # Patchy light drizzle
    1153: "400",  # Light drizzle
    1168: "400",  # Freezing drizzle
    1171: "401",  # Heavy freezing drizzle
    1204: "400",  # Light sleet
    1207: "401",  # Moderate or heavy sleet
    1210: "400",  # Patchy light snow
    1213: "400",  # Light snow
    1216: "401",  # Patchy moderate snow
    1219: "401",  # Moderate snow
    1222: "402",  # Patchy heavy snow
    1225: "402",  # Heavy snow
    1237: "403",  # Ice pellets
    1249: "400",  # Light sleet showers
    1252: "401",  # Moderate or heavy sleet showers
    1255: "400",  # Light snow showers
    1258: "401",  # Moderate or heavy snow showers
    1261: "403",  # Light showers of ice pellets
    1264: "403",  # Moderate or heavy showers of ice pellets
    
    # 雾
    1030: "104",  # Mist
    1135: "104",  # Fog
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

def get_weather_from_weatherapi(location):
    """从WeatherAPI.com获取真实天气数据"""
    print(f"\n🔍 [WeatherAPI调试] 开始处理请求: {location}")
    
    try:
        if not WEATHER_API_KEY:
            print(f"⚠️ [WeatherAPI调试] 未配置API Key")
            return None
        
        print(f"🔑 [WeatherAPI调试] API Key: {WEATHER_API_KEY[:8]}...")
        
        # 请求天气预报
        url = "http://api.weatherapi.com/v1/forecast.json"
        params = {
            "key": WEATHER_API_KEY,
            "q": location,
            "days": 7,
            "lang": "zh"
        }
        
        print(f"📡 [WeatherAPI调试] 请求URL: {url}")
        print(f"📦 [WeatherAPI调试] 请求参数: {params}")
        
        response = requests.get(url, params=params, timeout=15)
        
        print(f"✅ [WeatherAPI调试] 响应状态码: {response.status_code}")
        
        if response.status_code != 200:
            print(f"❌ [WeatherAPI调试] API请求失败: {response.status_code}")
            print(f"📄 [WeatherAPI调试] 响应内容: {response.text[:500]}")
            return None
        
        data = response.json()
        print(f"🔍 [WeatherAPI调试] 成功获取数据")
        
        if "error" in data:
            print(f"❌ [WeatherAPI调试] API返回错误: {data['error']}")
            return None
        
        # 转换数据格式
        daily_data = []
        forecast_days = data.get("forecast", {}).get("forecastday", [])
        
        for day in forecast_days:
            date_str = day.get("date")
            day_data = day.get("day", {})
            
            temp_max = round(day_data.get("maxtemp_c", 25))
            temp_min = round(day_data.get("mintemp_c", 15))
            condition_code = day_data.get("condition", {}).get("code", 1000)
            pop = day_data.get("daily_chance_of_rain", 0)
            
            # 映射天气代码
            icon_code = WEATHER_CONDITION_MAP.get(condition_code, "100")
            
            daily_data.append({
                "date": date_str,
                "tempMax": str(temp_max),
                "tempMin": str(temp_min),
                "iconDay": icon_code,
                "pop": str(pop)
            })
        
        print(f"✅ [WeatherAPI调试] 成功获取 {len(daily_data)} 天天气数据")
        return daily_data
        
    except requests.exceptions.Timeout:
        print(f"❌ [WeatherAPI调试] 请求超时")
        return None
    except requests.exceptions.ConnectionError:
        print(f"❌ [WeatherAPI调试] 网络连接错误")
        return None
    except Exception as e:
        print(f"❌ [WeatherAPI调试] 其他错误: {e}")
        import traceback
        traceback.print_exc()
        return None

@app.route('/api/weather/7d', methods=['GET'])
def get_weather_7d():
    location = request.args.get('location', '')
    
    if not location:
        return jsonify({"code": "400", "message": "缺少location参数"}), 400
    
    # 标准化城市名称
    location = location.strip()
    
    print(f"\n🎯 收到天气请求: {location}")
    print(f"   使用真实API: {USE_REAL_API}")
    
    # 优先尝试真实API
    if USE_REAL_API and WEATHER_API_KEY:
        real_data = get_weather_from_weatherapi(location)
        if real_data:
            print("✅ 返回WeatherAPI真实天气数据")
            return jsonify({
                "code": "200",
                "message": "success",
                "daily": real_data,
                "data_source": "weatherapi.com"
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

@app.route('/api/status', methods=['GET'])
def get_status():
    return jsonify({
        "status": "ok",
        "use_real_api": USE_REAL_API,
        "api_key_configured": bool(WEATHER_API_KEY),
        "data_source": "weatherapi.com" if USE_REAL_API and WEATHER_API_KEY else "mock_data"
    })

if __name__ == '__main__':
    print("=" * 60)
    print("🌤️ 天气API服务启动 (WeatherAPI.com版)")
    print("=" * 60)
    print(f"📡 真实API模式: {'启用' if USE_REAL_API else '禁用'}")
    print(f"🔑 API密钥配置: {'已配置' if WEATHER_API_KEY else '未配置'}")
    print(f"🌆 支持城市: {', '.join(MOCK_WEATHER_DATA.keys())}")
    print("=" * 60)
    
    app.run(host='0.0.0.0', port=5000, debug=True)
