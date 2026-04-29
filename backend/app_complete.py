#!/usr/bin/env python3
# 和风天气API完整集成版本

from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import json
import time
import jwt

app = Flask(__name__)
CORS(app)  # 允许跨域请求

# 和风天气配置
HEFENG_CONFIG = {
    "enabled": False,  # 设置为True启用真实API
    "api_host": "je359gfj22.re.qweatherapi.com",
    "private_key": """-----BEGIN PRIVATE KEY-----
MC4CAQAwBQYDK2VwBCIEIFRHx8diaBHnNfpzAuc/c2EAhOTYdQkuP+k/eQYcXHik
-----END PRIVATE KEY-----""",
    "kid": "CJ59BRBWA7",
    "sub": "35KX2ABAWN"
}

# 主要城市LocationID
CITY_LOCATION_ID = {
    "北京": "101010100",
    "上海": "101020100",
    "广州": "101280101",
    "深圳": "101280601",
    "杭州": "101210101",
    "成都": "101270101"
}

# 模拟天气数据（已优化）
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

# 和风天气图标映射
ICON_MAP = {
    "100": "100",
    "101": "101",
    "102": "102",
    "103": "101",
    "104": "101",
    "300": "300",
    "301": "301",
    "302": "302",
    "303": "302",
    "304": "302",
    "305": "305",
    "306": "306",
    "307": "307",
    "308": "308",
    "309": "309",
    "310": "310",
    "311": "311",
    "312": "312",
    "313": "313",
    "314": "314",
    "315": "315",
    "316": "316",
    "317": "317",
    "318": "318",
    "399": "399"
}

def generate_hefeng_jwt():
    """生成和风天气JWT Token"""
    try:
        header = {
            "alg": "EdDSA",
            "kid": HEFENG_CONFIG["kid"]
        }
        
        current_time = int(time.time())
        payload = {
            "sub": HEFENG_CONFIG["sub"],
            "iat": current_time - 30,
            "exp": current_time + 315360000
        }
        
        jwt_token = jwt.encode(
            payload,
            HEFENG_CONFIG["private_key"],
            algorithm="EdDSA",
            headers=header
        )
        
        return jwt_token
    except Exception as e:
        print(f"❌ JWT生成失败: {e}")
        return None

def get_weather_from_hefeng(location):
    """从和风天气API获取真实天气数据"""
    if not HEFENG_CONFIG["enabled"]:
        return None
    
    location_id = CITY_LOCATION_ID.get(location)
    if not location_id:
        return None
    
    jwt_token = generate_hefeng_jwt()
    if not jwt_token:
        return None
    
    try:
        url = f"https://{HEFENG_CONFIG['api_host']}/v7/weather/7d"
        headers = {
            "Authorization": f"Bearer {jwt_token}",
            "Accept": "application/json"
        }
        params = {
            "location": location_id
        }
        
        response = requests.get(url, params=params, headers=headers, timeout=15)
        
        if response.status_code != 200:
            print(f"❌ 和风天气API返回: {response.status_code}")
            return None
        
        data = response.json()
        
        if data.get("code") != "200":
            print(f"❌ 和风天气API错误: {data.get('code')}")
            return None
        
        # 转换数据格式
        daily_data = []
        for day in data.get("daily", []):
            daily_data.append({
                "date": day.get("fxDate"),
                "tempMax": day.get("tempMax"),
                "tempMin": day.get("tempMin"),
                "iconDay": ICON_MAP.get(day.get("iconDay"), day.get("iconDay")),
                "pop": day.get("pop", "0")
            })
        
        print(f"✅ 和风天气API调用成功")
        return daily_data
        
    except Exception as e:
        print(f"❌ 和风天气API调用失败: {e}")
        return None

@app.route('/api/weather/7d', methods=['GET'])
def get_weather_7d():
    location = request.args.get('location', '')
    
    if not location:
        return jsonify({"code": "400", "message": "缺少location参数"}), 400
    
    location = location.strip()
    
    print(f"\n🎯 收到天气请求: {location}")
    
    # 优先尝试真实API
    if HEFENG_CONFIG["enabled"]:
        real_data = get_weather_from_hefeng(location)
        if real_data:
            return jsonify({
                "code": "200",
                "message": "success",
                "daily": real_data,
                "data_source": "hefeng"
            })
    
    # 返回模拟数据
    if location in MOCK_WEATHER_DATA:
        print("✅ 返回模拟数据")
        data = MOCK_WEATHER_DATA[location]
        return jsonify({
            "code": "200",
            "message": "success",
            "daily": data["daily"],
            "data_source": "mock"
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
            "data_source": "default"
        })

@app.route('/api/status', methods=['GET'])
def get_status():
    return jsonify({
        "status": "ok",
        "hefeng_enabled": HEFENG_CONFIG["enabled"],
        "api_host": HEFENG_CONFIG["api_host"],
        "kid": HEFENG_CONFIG["kid"],
        "supported_cities": list(CITY_LOCATION_ID.keys())
    })

if __name__ == '__main__':
    print("=" * 60)
    print("🌤️ 天气API服务启动 (和风天气集成版)")
    print("=" * 60)
    print(f"📡 和风天气API: {'启用' if HEFENG_CONFIG['enabled'] else '禁用'}")
    print(f"🏠 API地址: {HEFENG_CONFIG['api_host']}")
    print(f"🌆 支持城市: {', '.join(CITY_LOCATION_ID.keys())}")
    print("=" * 60)
    print("\n💡 提示: 启用和风天气API需要:")
    print("   1. 在和风天气控制台上传公钥")
    print("   2. 将配置中的 enabled 设置为 True")
    print("=" * 60)
    
    app.run(host='0.0.0.0', port=5000, debug=True)
