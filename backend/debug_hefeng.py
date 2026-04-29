#!/usr/bin/env python3
# 调试和风天气API

import requests
import json

API_KEY = "3b23528096d347b9ade4a0db934c8d24"
TEST_LOCATION = "上海"

print("=" * 80)
print("🔍 和风天气API调试")
print("=" * 80)

print(f"\n📡 测试1: 城市搜索API")
print(f"   城市: {TEST_LOCATION}")
print(f"   API Key: {API_KEY[:10]}...")

try:
    city_url = f"https://geoapi.qweather.com/v2/city/lookup?location={TEST_LOCATION}&key={API_KEY}"
    print(f"\n   请求URL: {city_url}")
    
    city_response = requests.get(city_url, timeout=10)
    
    print(f"   响应状态码: {city_response.status_code}")
    print(f"   响应头: {city_response.headers}")
    print(f"   响应内容:")
    print(city_response.text)
    
    if city_response.status_code == 200:
        try:
            city_data = city_response.json()
            print(f"\n   JSON解析成功:")
            print(json.dumps(city_data, indent=2, ensure_ascii=False))
        except Exception as e:
            print(f"\n   JSON解析失败: {e}")
            
except Exception as e:
    print(f"\n❌ 请求失败: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 80)
print("📡 测试2: 直接使用城市ID")
print("=" * 80)

# 上海的城市ID是101020100
print("\n使用上海的固定城市ID (101020100)")

try:
    weather_url = f"https://devapi.qweather.com/v7/weather/7d?location=101020100&key={API_KEY}"
    print(f"\n   请求URL: {weather_url}")
    
    weather_response = requests.get(weather_url, timeout=10)
    
    print(f"   响应状态码: {weather_response.status_code}")
    print(f"   响应头: {weather_response.headers}")
    print(f"   响应内容:")
    print(weather_response.text)
    
    if weather_response.status_code == 200:
        try:
            weather_data = weather_response.json()
            print(f"\n   JSON解析成功:")
            print(json.dumps(weather_data, indent=2, ensure_ascii=False))
        except Exception as e:
            print(f"\n   JSON解析失败: {e}")
            
except Exception as e:
    print(f"\n❌ 请求失败: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 80)
