#!/usr/bin/env python3
# 测试Open-Meteo API

import requests
import json

print("=" * 80)
print("🌤️ 测试Open-Meteo免费天气API")
print("=" * 80)

# 测试上海天气
latitude = 31.2304
longitude = 121.4737

print(f"\n测试城市: 上海")
print(f"坐标: {latitude}, {longitude}")

try:
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "daily": ["weather_code", "temperature_2m_max", "temperature_2m_min", "precipitation_probability_max"],
        "timezone": "Asia/Shanghai",
        "forecast_days": 7
    }
    
    print(f"\n请求URL: {url}")
    response = requests.get(url, params=params, timeout=10)
    
    print(f"状态码: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"\n✅ API调用成功！")
        print(f"\n返回数据:")
        print(json.dumps(data, indent=2, ensure_ascii=False))
        
        print(f"\n📊 7天天气预报:")
        for i in range(7):
            date = data["daily"]["time"][i]
            tmax = round(data["daily"]["temperature_2m_max"][i])
            tmin = round(data["daily"]["temperature_2m_min"][i])
            code = data["daily"]["weather_code"][i]
            pop = data["daily"]["precipitation_probability_max"][i]
            print(f"   {date}: {tmin}°C / {tmax}°C, 天气代码:{code}, 降水概率:{pop}%")
    else:
        print(f"\n❌ 请求失败: {response.status_code}")
        print(f"响应内容: {response.text}")
        
except Exception as e:
    print(f"\n❌ 请求异常: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 80)
