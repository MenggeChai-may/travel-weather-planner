#!/usr/bin/env python3
# 真实天气API验证脚本

import requests
import json
from datetime import datetime

print("=" * 80)
print("🌤️ 真实天气API功能验证")
print("=" * 80)

# 测试1: 检查和风天气API是否可用
print("\n" + "=" * 80)
print("1️⃣ 测试和风天气API连接")
print("=" * 80)

API_KEY = "3b23528096d347b9ade4a0db934c8d24"
TEST_LOCATION = "上海"

try:
    # 先测试城市搜索API
    city_url = f"https://geoapi.qweather.com/v2/city/lookup?location={TEST_LOCATION}&key={API_KEY}"
    city_response = requests.get(city_url, timeout=10)
    city_data = city_response.json()
    
    if city_data.get("code") == "200" and city_data.get("location"):
        location_id = city_data["location"][0]["id"]
        city_name = city_data["location"][0]["name"]
        print(f"✅ 城市搜索成功: {city_name} (ID: {location_id})")
        
        # 再测试天气预报API
        weather_url = f"https://api.qweather.com/v7/weather/7d?location={location_id}&key={API_KEY}"
        weather_response = requests.get(weather_url, timeout=10)
        weather_data = weather_response.json()
        
        if weather_data.get("code") == "200":
            print("✅ 天气预报API调用成功")
            
            today = weather_data["daily"][0]
            print(f"\n📊 今天({today['fxDate']})的天气:")
            print(f"   温度: {today['tempMin']}°C / {today['tempMax']}°C")
            print(f"   天气: {today['textDay']}")
            print(f"   风向: {today['windDirDay']}")
            print(f"   风力: {today['windScaleDay']}级")
            print(f"   相对湿度: {today['humidity']}%")
            
        else:
            print(f"⚠️  天气预报API返回错误: {weather_data.get('code')}")
    else:
        print(f"⚠️  城市搜索失败: {city_data.get('code')}")
        
except Exception as e:
    print(f"❌ API连接测试失败: {e}")

# 测试2: 检查本地后端API
print("\n" + "=" * 80)
print("2️⃣ 测试本地后端API")
print("=" * 80)

try:
    local_url = f"http://localhost:5000/api/weather/7d?location={TEST_LOCATION}"
    local_response = requests.get(local_url, timeout=10)
    local_data = local_response.json()
    
    if local_data.get("code") == "200" and local_data.get("daily"):
        print("✅ 本地后端API调用成功")
        print(f"📡 数据来源: {local_data.get('data_source', 'unknown')}")
        
        today_local = local_data["daily"][0]
        print(f"\n📊 本地API返回的天气:")
        print(f"   日期: {today_local['date']}")
        print(f"   温度: {today_local['tempMin']}°C / {today_local['tempMax']}°C")
        print(f"   天气代码: {today_local['iconDay']}")
        print(f"   降水概率: {today_local['pop']}%")
    else:
        print(f"⚠️  本地后端API返回异常")
        
except Exception as e:
    print(f"❌ 本地后端API测试失败: {e}")
    import traceback
    traceback.print_exc()

# 测试3: API状态检查
print("\n" + "=" * 80)
print("3️⃣ API健康状态检查")
print("=" * 80)

try:
    status_url = "http://localhost:5000/api/status"
    status_response = requests.get(status_url, timeout=5)
    status_data = status_response.json()
    
    print(f"✅ API状态: {status_data.get('status', 'unknown')}")
    print(f"📡 真实API模式: {status_data.get('use_real_api', False)}")
    print(f"🔑 API密钥: {status_data.get('api_key_configured', False)}")
    
except Exception as e:
    print(f"⚠️  状态检查失败: {e}")

print("\n" + "=" * 80)
print("✅ 验证完成！")
print("=" * 80)
