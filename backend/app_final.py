#!/usr/bin/env python3
# Open-Meteo天气API - 完全移除Mock数据！

from flask import Flask, request, jsonify
from flask_cors import CORS
import requests

app = Flask(__name__)
CORS(app)

# 城市坐标映射
CITY_COORDINATES = {
    "北京": {"lat": 39.9042, "lon": 116.4074},
    "上海": {"lat": 31.2304, "lon": 121.4737},
    "广州": {"lat": 23.1291, "lon": 113.2644},
    "深圳": {"lat": 22.5431, "lon": 114.0579},
    "杭州": {"lat": 30.2500, "lon": 120.1667},
    "成都": {"lat": 30.5728, "lon": 104.0668}
}

@app.route('/api/weather/7d', methods=['GET'])
def get_weather():
    location = request.args.get('location', '')
    
    if not location:
        return jsonify({"code": "400", "message": "缺少location参数"}), 400
    
    # 查找城市坐标
    city_data = CITY_COORDINATES.get(location)
    if not city_data:
        return jsonify({"code": "404", "message": f"未找到城市: {location}"}), 404
    
    # 直接调用Open-Meteo - 没有任何Mock数据回退！
    try:
        url = "https://api.open-meteo.com/v1/forecast"
        params = {
            "latitude": city_data["lat"],
            "longitude": city_data["lon"],
            "daily": ["temperature_2m_max", "temperature_2m_min", 
                      "weather_code", "precipitation_probability_mean"],
            "timezone": "Asia/Shanghai",
            "forecast_days": 7
        }
        
        response = requests.get(url, params=params, timeout=15)
        
        if response.status_code != 200:
            return jsonify({
                "code": "500", 
                "message": f"API请求失败: {response.status_code} - {response.text}"
            }), 500
        
        data = response.json()
        
        # 转换数据格式
        daily_forecast = []
        for i in range(7):
            weather_code = data["daily"]["weather_code"][i]
            temp_max = round(data["daily"]["temperature_2m_max"][i])
            temp_min = round(data["daily"]["temperature_2m_min"][i])
            pop = data["daily"]["precipitation_probability_mean"][i]
            
            # 天气图标映射
            icon_code = "100"
            if weather_code <= 3:
                icon_code = "100" if weather_code == 0 else "101" if weather_code == 1 else "102"
            elif 45 <= weather_code <= 48:
                icon_code = "300"
            elif 51 <= weather_code <= 57:
                icon_code = "301" if weather_code <= 55 else "302"
            elif 61 <= weather_code <= 67:
                icon_code = "305" if weather_code <= 65 else "306"
            elif 71 <= weather_code <= 77:
                icon_code = "400" if weather_code <= 73 else "401" if weather_code <= 75 else "403"
            elif 80 <= weather_code <= 82:
                icon_code = "305"
            elif 85 <= weather_code <= 86:
                icon_code = "400"
            elif 95 <= weather_code <= 99:
                icon_code = "305"
            
            daily_forecast.append({
                "date": data["daily"]["time"][i],
                "tempMax": str(temp_max),
                "tempMin": str(temp_min),
                "iconDay": icon_code,
                "pop": str(pop)
            })
        
        return jsonify({
            "code": "200",
            "message": "success",
            "daily": daily_forecast,
            "data_source": "Open-Meteo (NO MOCK DATA!)",
            "note": "完全使用真实API，没有任何Mock数据回退"
        })
    
    except Exception as e:
        import traceback
        return jsonify({
            "code": "500",
            "message": f"请求失败: {str(e)}",
            "traceback": traceback.format_exc()
        }), 500

@app.route('/api/status', methods=['GET'])
def get_status():
    return jsonify({
        "status": "ok",
        "data_source": "Open-Meteo",
        "mock_data_enabled": False,
        "note": "完全移除Mock数据！"
    })

if __name__ == '__main__':
    print("=" * 80)
    print("🌤️ Open-Meteo天气API - 完全移除Mock数据！")
    print("=" * 80)
    print("✅ 数据来源：Open-Meteo (真实数据)")
    print("❌ Mock数据：完全禁用！")
    print("=" * 80)
    app.run(host='0.0.0.0', port=5000, debug=False)
