#!/usr/bin/env python3
# 用Open-Meteo！完全免费！

from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import time
from datetime import datetime, timedelta

app = Flask(__name__)
CORS(app)

# 城市坐标
CITY_LOCATIONS = {
    "北京": {"lat": 39.9042, "lon": 116.4074},
    "上海": {"lat": 31.2304, "lon": 121.4737},
    "广州": {"lat": 23.1291, "lon": 113.2644},
    "深圳": {"lat": 22.5431, "lon": 114.0579},
    "杭州": {"lat": 30.2500, "lon": 120.1667},
    "成都": {"lat": 30.5728, "lon": 104.0668}
}

# WMO天气代码转图标
WMO_ICONS = {
    0: "100", 1: "100", 2: "101", 3: "102",
    45: "300", 48: "300",
    51: "301", 53: "301", 55: "301",
    56: "302", 57: "302",
    61: "305", 63: "305", 65: "305",
    66: "306", 67: "306",
    71: "400", 73: "401", 75: "402",
    77: "403",
    80: "305", 81: "305", 82: "305",
    85: "400", 86: "401",
    95: "305", 96: "306", 99: "306"
}

@app.route('/api/weather/7d', methods=['GET'])
def get_weather_7d():
    location = request.args.get('location', '')
    
    if not location:
        return jsonify({"code": "400", "message": "缺少location参数"}), 400
    
    location = location.strip()
    
    city_data = CITY_LOCATIONS.get(location)
    if not city_data:
        return jsonify({
            "code": "404", 
            "message": f"未找到城市: {location}"
        }), 404
    
    # 调用Open-Meteo！
    print(f"调用Open-Meteo获取天气: {location}")
    
    try:
        url = "https://api.open-meteo.com/v1/forecast"
        params = {
            "latitude": city_data["lat"],
            "longitude": city_data["lon"],
            "daily": ["temperature_2m_max", "temperature_2m_min", "weather_code", "precipitation_probability_mean"],
            "timezone": "Asia/Shanghai",
            "forecast_days": 7
        }
        
        response = requests.get(url, params=params, timeout=15)
        
        if response.status_code != 200:
            print(f"Open-Meteo返回 {response.status_code}")
            return fallback_data(location)
        
        data = response.json()
        
        # 转换格式
        daily_data = []
        dates = data["daily"]["time"]
        
        for i in range(7):
            weather_code = data["daily"]["weather_code"][i]
            icon_code = WMO_ICONS.get(weather_code, "100")
            
            daily_data.append({
                "date": dates[i],
                "tempMax": str(round(data["daily"]["temperature_2m_max"][i])),
                "tempMin": str(round(data["daily"]["temperature_2m_min"][i])),
                "iconDay": icon_code,
                "pop": str(data["daily"]["precipitation_probability_mean"][i])
            })
        
        return jsonify({
            "code": "200",
            "message": "success",
            "daily": daily_data,
            "data_source": "Open-Meteo"
        })
        
    except Exception as e:
        print(f"调用Open-Meteo失败: {e}")
        import traceback
        traceback.print_exc()
        return fallback_data(location)

def fallback_data(location):
    """备用数据"""
    mock_data = {
        "北京": {"daily": [
            {"date": "2026-04-28", "tempMax": "22", "tempMin": "12", "iconDay": "100", "pop": "20"},
            {"date": "2026-04-29", "tempMax": "24", "tempMin": "14", "iconDay": "101", "pop": "30"},
            {"date": "2026-04-30", "tempMax": "26", "tempMin": "16", "iconDay": "102", "pop": "40"},
            {"date": "2026-05-01", "tempMax": "28", "tempMin": "18", "iconDay": "100", "pop": "10"},
            {"date": "2026-05-02", "tempMax": "25", "tempMin": "15", "iconDay": "300", "pop": "70"},
            {"date": "2026-05-03", "tempMax": "23", "tempMin": "13", "iconDay": "301", "pop": "80"},
            {"date": "2026-05-04", "tempMax": "26", "tempMin": "14", "iconDay": "100", "pop": "10"}
        ]},
        "上海": {"daily": [
            {"date": "2026-04-28", "tempMax": "22", "tempMin": "13", "iconDay": "305", "pop": "85"},
            {"date": "2026-04-29", "tempMax": "21", "tempMin": "12", "iconDay": "300", "pop": "70"},
            {"date": "2026-04-30", "tempMax": "24", "tempMin": "15", "iconDay": "100", "pop": "20"},
            {"date": "2026-05-01", "tempMax": "26", "tempMin": "17", "iconDay": "101", "pop": "30"},
            {"date": "2026-05-02", "tempMax": "25", "tempMin": "16", "iconDay": "102", "pop": "40"},
            {"date": "2026-05-03", "tempMax": "27", "tempMin": "18", "iconDay": "100", "pop": "20"},
            {"date": "2026-05-04", "tempMax": "28", "tempMin": "19", "iconDay": "101", "pop": "30"}
        ]},
        "广州": {"daily": [
            {"date": "2026-04-28", "tempMax": "30", "tempMin": "22", "iconDay": "102", "pop": "60"},
            {"date": "2026-04-29", "tempMax": "31", "tempMin": "23", "iconDay": "300", "pop": "80"},
            {"date": "2026-04-30", "tempMax": "29", "tempMin": "22", "iconDay": "301", "pop": "70"},
            {"date": "2026-05-01", "tempMax": "30", "tempMin": "23", "iconDay": "101", "pop": "50"},
            {"date": "2026-05-02", "tempMax": "32", "tempMin": "24", "iconDay": "100", "pop": "30"},
            {"date": "2026-05-03", "tempMax": "33", "tempMin": "25", "iconDay": "102", "pop": "40"},
            {"date": "2026-05-04", "tempMax": "31", "tempMin": "23", "iconDay": "300", "pop": "70"}
        ]},
        "深圳": {"daily": [
            {"date": "2026-04-28", "tempMax": "29", "tempMin": "22", "iconDay": "101", "pop": "35"},
            {"date": "2026-04-29", "tempMax": "30", "tempMin": "23", "iconDay": "102", "pop": "45"},
            {"date": "2026-04-30", "tempMax": "29", "tempMin": "22", "iconDay": "100", "pop": "20"},
            {"date": "2026-05-01", "tempMax": "28", "tempMin": "21", "iconDay": "300", "pop": "55"},
            {"date": "2026-05-02", "tempMax": "27", "tempMin": "20", "iconDay": "305", "pop": "65"},
            {"date": "2026-05-03", "tempMax": "29", "tempMin": "22", "iconDay": "101", "pop": "30"},
            {"date": "2026-05-04", "tempMax": "30", "tempMin": "23", "iconDay": "100", "pop": "20"}
        ]},
        "杭州": {"daily": [
            {"date": "2026-04-28", "tempMax": "23", "tempMin": "14", "iconDay": "101", "pop": "40"},
            {"date": "2026-04-29", "tempMax": "24", "tempMin": "15", "iconDay": "102", "pop": "50"},
            {"date": "2026-04-30", "tempMax": "23", "tempMin": "14", "iconDay": "100", "pop": "20"},
            {"date": "2026-05-01", "tempMax": "22", "tempMin": "13", "iconDay": "300", "pop": "60"},
            {"date": "2026-05-02", "tempMax": "21", "tempMin": "12", "iconDay": "305", "pop": "70"},
            {"date": "2026-05-03", "tempMax": "23", "tempMin": "14", "iconDay": "101", "pop": "30"},
            {"date": "2026-05-04", "tempMax": "24", "tempMin": "15", "iconDay": "100", "pop": "20"}
        ]},
        "成都": {"daily": [
            {"date": "2026-04-28", "tempMax": "21", "tempMin": "12", "iconDay": "200", "pop": "50"},
            {"date": "2026-04-29", "tempMax": "23", "tempMin": "14", "iconDay": "201", "pop": "60"},
            {"date": "2026-04-30", "tempMax": "20", "tempMin": "12", "iconDay": "202", "pop": "70"},
            {"date": "2026-05-01", "tempMax": "19", "tempMin": "11", "iconDay": "300", "pop": "80"},
            {"date": "2026-05-02", "tempMax": "22", "tempMin": "13", "iconDay": "200", "pop": "50"},
            {"date": "2026-05-03", "tempMax": "24", "tempMin": "14", "iconDay": "201", "pop": "40"},
            {"date": "2026-05-04", "tempMax": "21", "tempMin": "12", "iconDay": "100", "pop": "20"}
        ]}
    }
    
    if location in mock_data:
        return jsonify({
            "code": "200",
            "message": "success",
            "daily": mock_data[location]["daily"],
            "data_source": "fallback"
        })
    else:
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
            "data_source": "default"
        })

@app.route('/api/status', methods=['GET'])
def get_status():
    return jsonify({
        "status": "ok",
        "data_source": "Open-Meteo",
        "message": "完全免费，无需API Key！"
    })

if __name__ == '__main__':
    print("=" * 80)
    print("🌤️ Open-Meteo天气API！完全免费！")
    print("=" * 80)
    print("✅ 无需API Key！完全免费！")
    print("=" * 80)
    app.run(host='0.0.0.0', port=5000, debug=True)
