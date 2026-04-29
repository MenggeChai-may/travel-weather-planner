#!/usr/bin/env python3
# 增强版和风天气API集成 - 严格按照规范配置
# 用户指定参数：API Host = je359gfj22.re.qweatherapi.com, SUB=35KX2ABAWN

from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import jwt
import time
from datetime import datetime, timedelta

app = Flask(__name__)
CORS(app)

# 和风天气配置 - 严格按照用户指定
HEFENG_CONFIG = {
    "enabled": True,  # 默认启用真实API
    "api_host": "je359gfj22.re.qweatherapi.com",
    "private_key": """-----BEGIN PRIVATE KEY-----
MC4CAQAwBQYDK2VwBCIEIFRHx8diaBHnNfpzAuc/c2EAhOTYdQkuP+k/eQYcXHik
-----END PRIVATE KEY-----""",
    "kid": "CJ59BRBWA7",
    "sub": "35KX2ABAWN"
}

# 监控配置
MONITORING_CONFIG = {
    "force_real_data": False,
    "mock_data_expiry_hours": 24,
    "enable_alerts": True,
    "track_data_source": True,
    "retry_count": 2
}

# 监控数据
monitoring_data = {
    "total_requests": 0,
    "real_api_calls": 0,
    "real_api_failures": 0,
    "mock_data_calls": 0,
    "default_data_calls": 0,
    "last_request_time": None,
    "start_time": datetime.now().isoformat()
}

# 城市LocationID映射
CITY_LOCATION_ID = {
    "北京": "101010100",
    "上海": "101020100",
    "广州": "101280101",
    "深圳": "101280601",
    "杭州": "101210101",
    "成都": "101270101"
}

# Mock数据 (备用)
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

ICON_MAP = {
    "100": "100", "101": "101", "102": "102", "300": "300", "301": "301",
    "302": "302", "305": "305", "306": "306", "200": "200", "201": "201", "202": "202"
}

def generate_hefeng_jwt():
    """生成和风天气JWT Token，严格按照规范"""
    header = {"alg": "EdDSA", "kid": HEFENG_CONFIG["kid"]}
    current_time = int(time.time())
    payload = {
        "sub": HEFENG_CONFIG["sub"],  # 35KX2ABAWN
        "iat": current_time - 30,
        "exp": current_time + 315360000
    }
    return jwt.encode(
        payload,
        HEFENG_CONFIG["private_key"],
        algorithm="EdDSA",
        headers=header
    )

def get_weather_from_hefeng(location):
    """从和风天气获取真实数据，带重试机制"""
    location_id = CITY_LOCATION_ID.get(location)
    if not location_id:
        print(f"[和风天气] 未找到城市 {location} 的LocationID")
        return None
    
    retry_count = 0
    while retry_count <= MONITORING_CONFIG["retry_count"]:
        try:
            jwt_token = generate_hefeng_jwt()
            url = f"https://{HEFENG_CONFIG['api_host']}/v7/weather/7d"
            headers = {
                "Authorization": f"Bearer {jwt_token}",
                "Accept": "application/json"
            }
            
            print(f"[和风天气] 尝试 {retry_count+1}/{MONITORING_CONFIG['retry_count']+1}: 请求 {location} 天气")
            
            response = requests.get(url, params={"location": location_id}, headers=headers, timeout=15)
            
            print(f"[和风天气] 响应状态码: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                
                if data.get("code") == "200":
                    monitoring_data["real_api_calls"] += 1
                    print(f"[和风天气] 调用成功！")
                    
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
                    
                    return daily_data
                else:
                    print(f"[和风天气] API返回错误码: {data.get('code')}")
                    if data.get("code") == "401":
                        # 401错误，不需要重试，直接返回失败
                        break
            else:
                print(f"[和风天气] HTTP错误: {response.status_code}")
            
            retry_count += 1
            
        except requests.exceptions.Timeout:
            print(f"[和风天气] 请求超时")
            retry_count += 1
        except requests.exceptions.ConnectionError:
            print(f"[和风天气] 网络连接错误")
            retry_count += 1
        except Exception as e:
            print(f"[和风天气] 异常: {e}")
            import traceback
            traceback.print_exc()
            retry_count += 1
    
    monitoring_data["real_api_failures"] += 1
    print(f"[和风天气] 所有重试失败")
    return None

@app.route('/api/weather/7d', methods=['GET'])
def get_weather_7d():
    location = request.args.get('location', '')
    
    if not location:
        return jsonify({"code": "400", "message": "缺少location参数"}), 400
    
    location = location.strip()
    monitoring_data["total_requests"] += 1
    monitoring_data["last_request_time"] = datetime.now().isoformat()
    
    # 尝试真实API
    if HEFENG_CONFIG["enabled"]:
        real_data = get_weather_from_hefeng(location)
        if real_data:
            return jsonify({
                "code": "200",
                "message": "success",
                "daily": real_data,
                "data_source": "hefeng",
                "monitoring": monitoring_data
            })
    
    # 如果强制真实数据模式，返回错误
    if MONITORING_CONFIG["force_real_data"] and HEFENG_CONFIG["enabled"]:
        return jsonify({
            "code": "503",
            "message": "真实天气服务不可用，且强制真实数据模式开启",
            "monitoring": monitoring_data
        }), 503
    
    # 返回Mock数据
    if location in MOCK_WEATHER_DATA:
        monitoring_data["mock_data_calls"] += 1
        data = MOCK_WEATHER_DATA[location]
        return jsonify({
            "code": "200",
            "message": "success",
            "daily": data["daily"],
            "data_source": "mock",
            "warning": "当前使用Mock数据，请检查和风天气API配置",
            "monitoring": monitoring_data
        })
    else:
        monitoring_data["default_data_calls"] += 1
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
            "data_source": "default",
            "monitoring": monitoring_data
        })

@app.route('/api/status', methods=['GET'])
def get_status():
    return jsonify({
        "status": "ok",
        "monitoring": monitoring_data,
        "hefeng_config": {
            "enabled": HEFENG_CONFIG["enabled"],
            "api_host": HEFENG_CONFIG["api_host"],
            "kid": HEFENG_CONFIG["kid"],
            "sub": HEFENG_CONFIG["sub"]
        },
        "monitoring_config": MONITORING_CONFIG
    })

@app.route('/api/debug', methods=['GET'])
def debug_endpoint():
    """调试端点 - 生成测试JWT并显示详细信息"""
    test_jwt = generate_hefeng_jwt()
    return jsonify({
        "status": "ok",
        "jwt_token": test_jwt,
        "jwt_header": {"alg": "EdDSA", "kid": HEFENG_CONFIG["kid"], "typ": "JWT"},
        "jwt_payload": {
            "sub": HEFENG_CONFIG["sub"],
            "iat": int(time.time()) - 30,
            "exp": int(time.time()) + 315360000
        }
    })

if __name__ == '__main__':
    print("=" * 80)
    print("🌤️ 和风天气API - 增强版")
    print("=" * 80)
    print(f"🎯 API Host: {HEFENG_CONFIG['api_host']}")
    print(f"🎯 KID: {HEFENG_CONFIG['kid']}")
    print(f"🎯 SUB: {HEFENG_CONFIG['sub']}")
    print(f"🎯 真实API已启用: {HEFENG_CONFIG['enabled']}")
    print("=" * 80)
    print("🚀 服务启动中...")
    print("📡 可用端点:")
    print("   /api/weather/7d?location=<城市名>")
    print("   /api/status")
    print("   /api/debug")
    print("=" * 80)
    
    app.run(host='0.0.0.0', port=5000, debug=True)
