#!/usr/bin/env python3
# 测试和风天气API - 详细调试版

import requests
import json

API_KEY = "3b23528096d347b9ade4a0db934c8d24"
TEST_LOCATION = "上海"

print("=" * 100)
print("🔍 和风天气API详细调试")
print("=" * 100)
print(f"📅 测试时间: {__import__('datetime').datetime.now()}")
print(f"📍 测试城市: {TEST_LOCATION}")
print(f"🔑 API Key: {API_KEY[:10]}...")
print("=" * 100)

# 1. 首先测试城市查找API
print("\n" + "=" * 100)
print("1️⃣  测试城市查找API")
print("=" * 100)

try:
    city_url = "https://geoapi.qweather.com/v2/city/lookup"
    params = {"location": TEST_LOCATION, "key": API_KEY}
    
    print(f"\n📡 请求URL: {city_url}")
    print(f"📦 请求参数: {params}")
    
    response = requests.get(city_url, params=params, timeout=15)
    
    print(f"\n✅ 响应状态码: {response.status_code}")
    print(f"📋 响应头: {dict(response.headers)}")
    
    print(f"\n📄 响应内容:")
    print(response.text)
    
    if response.status_code == 200:
        try:
            data = response.json()
            print(f"\n🔍 JSON解析结果:")
            print(json.dumps(data, indent=4, ensure_ascii=False))
            
            if data.get("code") == "200" and data.get("location"):
                city_id = data["location"][0]["id"]
                city_name = data["location"][0]["name"]
                print(f"\n✅ 找到城市: {city_name} (ID: {city_id})")
                
                # 2. 测试天气API
                print("\n" + "=" * 100)
                print("2️⃣  测试天气API - 尝试多个端点")
                print("=" * 100)
                
                api_endpoints = [
                    "https://api.qweather.com/v7/weather/7d",
                    "https://devapi.qweather.com/v7/weather/7d",
                ]
                
                for i, endpoint in enumerate(api_endpoints, 1):
                    print(f"\n📡 [{i}/{len(api_endpoints)}] 尝试端点: {endpoint}")
                    
                    try:
                        weather_url = endpoint
                        weather_params = {"location": city_id, "key": API_KEY}
                        
                        print(f"📦 请求参数: {weather_params}")
                        
                        weather_response = requests.get(weather_url, params=weather_params, timeout=15)
                        
                        print(f"\n✅ 响应状态码: {weather_response.status_code}")
                        print(f"📋 响应头: {dict(weather_response.headers)}")
                        
                        print(f"\n📄 响应内容:")
                        print(weather_response.text)
                        
                        if weather_response.status_code == 200:
                            try:
                                weather_data = weather_response.json()
                                print(f"\n🔍 JSON解析结果:")
                                print(json.dumps(weather_data, indent=4, ensure_ascii=False))
                                
                                if weather_data.get("code") == "200":
                                    print(f"\n✅ 成功获取天气数据！")
                                    print("📊 今天的天气:")
                                    today = weather_data["daily"][0]
                                    print(f"   日期: {today['fxDate']}")
                                    print(f"   温度: {today['tempMin']}°C / {today['tempMax']}°C")
                                    print(f"   天气: {today['textDay']}")
                                    break
                            except Exception as e:
                                print(f"\n❌ JSON解析失败: {e}")
                                import traceback
                                traceback.print_exc()
                        
                    except Exception as e:
                        print(f"\n❌ 请求失败: {e}")
                        import traceback
                        traceback.print_exc()
                
        except Exception as e:
            print(f"\n❌ JSON解析失败: {e}")
            import traceback
            traceback.print_exc()

except Exception as e:
    print(f"\n❌ 请求失败: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 100)
print("📋 排查建议:")
print("=" * 100)
print("1. 检查API Key是否有效")
print("2. 检查API Key是否有访问权限")
print("3. 确认使用的API端点是否正确")
print("4. 检查和风天气开发者控制台的配置")
print("=" * 100)
