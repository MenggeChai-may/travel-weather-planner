#!/usr/bin/env python3
# 和风天气API集成 - 按照官方文档规范实现

from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import json
import os

app = Flask(__name__)
CORS(app)  # 允许跨域请求

# 和风天气API配置 - 按照官方文档规范
# 文档参考: /Users/bytedance/Documents/trae_projects/learn_first/调用方案.md
# 请求路径: /v7/weather/{days}
# 认证方式: Authorization: Bearer your_token
# 查询参数: location, lang, unit
HEFENG_TOKEN = os.environ.get("HEFENG_TOKEN", "3b23528096d347b9ade4a0db934c8d24")
USE_REAL_API = True  # 设置为True以使用真实API

# 和风天气图标映射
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

# 主要城市LocationID
CITY_LOCATION_ID = {
    "北京": "101010100",
    "上海": "101020100",
    "广州": "101280101",
    "深圳": "101280601",
    "杭州": "101210101",
    "成都": "101270101",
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

def get_weather_from_qweather(location):
    """按照和风天气官方文档规范调用API"""
    print(f"\n🔍 [和风天气调试] 开始处理请求: {location}")
    
    try:
        if not HEFENG_TOKEN:
            print(f"⚠️ [和风天气调试] 未配置Token")
            return None
        
        # 获取城市LocationID
        location_id = CITY_LOCATION_ID.get(location)
        if not location_id:
            print(f"⚠️ [和风天气调试] 未找到城市 {location} 的LocationID")
            return None
        
        # 按照文档规范构建请求
        # 请求路径: /v7/weather/7d
        # 认证方式: Authorization: Bearer your_token
        # 查询参数: location
        
        url = "https://api.qweather.com/v7/weather/7d"
        headers = {
            "Authorization": f"Bearer {HEFENG_TOKEN}",
            "Accept": "application/json"
        }
        params = {
            "location": location_id
        }
        
        print(f"📡 [和风天气调试] 请求URL: {url}")
        print(f"📦 [和风天气调试] 请求参数: {params}")
        print(f"🔑 [和风天气调试] 请求头: {headers}")
        
        response = requests.get(url, params=params, headers=headers, timeout=15)
        
        print(f"✅ [和风天气调试] 响应状态码: {response.status_code}")
        print(f"📋 [和风天气调试] 响应头: {dict(response.headers)}")
        
        if response.status_code != 200:
            print(f"❌ [和风天气调试] API请求失败: {response.status_code}")
            print(f"📄 [和风天气调试] 响应内容: {response.text}")
            return None
        
        data = response.json()
        print(f"🔍 [和风天气调试] 响应内容: {json.dumps(data, ensure_ascii=False)[:800]}")
        
        if data.get("code") != "200":
            print(f"❌ [和风天气调试] API返回错误码: {data.get('code')}")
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
        
        print(f"✅ [和风天气调试] 成功获取 {len(daily_data)} 天天气数据")
        return daily_data
        
    except requests.exceptions.Timeout:
        print(f"❌ [和风天气调试] 请求超时")
        return None
    except requests.exceptions.ConnectionError:
        print(f"❌ [和风天气调试] 网络连接错误")
        return None
    except Exception as e:
        print(f"❌ [和风天气调试] 其他错误: {e}")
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
    if USE_REAL_API and HEFENG_TOKEN:
        real_data = get_weather_from_qweather(location)
        if real_data:
            print("✅ 返回和风天气真实数据")
            return jsonify({
                "code": "200",
                "message": "success",
                "daily": real_data,
                "data_source": "qweather.com"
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
        "token_configured": bool(HEFENG_TOKEN),
        "data_source": "qweather.com" if USE_REAL_API and HEFENG_TOKEN else "mock_data"
    })

if __name__ == '__main__':
    print("=" * 60)
    print("🌤️ 天气API服务启动 (和风天气官方规范版)")
    print("=" * 60)
    print(f"📡 真实API模式: {'启用' if USE_REAL_API else '禁用'}")
    print(f"🔑 Token配置: {'已配置' if HEFENG_TOKEN else '未配置'}")
    print(f"🌆 支持城市: {', '.join(CITY_LOCATION_ID.keys())}")
    print("=" * 60)
    
    app.run(host='0.0.0.0', port=5000, debug=True)
