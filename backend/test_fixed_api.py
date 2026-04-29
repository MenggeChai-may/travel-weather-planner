#!/usr/bin/env python3
# 测试修正后的和风天气API

import requests
import json

API_KEY = "3b23528096d347b9ade4a0db934c8d24"

print("=" * 80)
print("🌤️ 测试修正后的和风天气API")
print("=" * 80)

# 使用已知的上海城市ID
SHANGHAI_ID = "101020100"

print(f"\n测试上海天气 (ID: {SHANGHAI_ID})")

try:
    weather_url = f"https://api.qweather.com/v7/weather/7d?location={SHANGHAI_ID}&key={API_KEY}"
    print(f"请求: {weather_url}")
    
    weather_response = requests.get(weather_url, timeout=10)
    
    print(f"状态码: {weather_response.status_code}")
    
    if weather_response.status_code == 200:
        weather_data = weather_response.json()
        print(f"\n响应数据:")
        print(json.dumps(weather_data, indent=2, ensure_ascii=False))
        
        if weather_data.get("code") == "200":
            print(f"\n✅ API调用成功!")
            today = weather_data["daily"][0]
            print(f"   日期: {today['fxDate']}")
            print(f"   温度: {today['tempMin']}°C / {today['tempMax']}°C")
            print(f"   天气: {today['textDay']}")
            print(f"   天气图标: {today['iconDay']}")
            print(f"   降水概率: {today['pop']}%")
        else:
            print(f"\n❌ API返回错误: {weather_data.get('code')}")
    else:
        print(f"响应内容: {weather_response.text}")
        
except Exception as e:
    print(f"\n❌ 请求失败: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 80)
