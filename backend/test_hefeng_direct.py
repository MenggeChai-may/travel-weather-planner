#!/usr/bin/env python3
# 直接测试和风天气API - 使用已知的城市ID

import requests
import json

API_KEY = "3b23528096d347b9ade4a0db934c8d24"
CITY_ID = "101020100"  # 上海的城市ID

print("=" * 100)
print("🔍 和风天气API - 直接测试天气端点")
print("=" * 100)
print(f"📍 城市ID: {CITY_ID} (上海)")
print(f"🔑 API Key: {API_KEY[:10]}...")
print("=" * 100)

# 测试所有可能的天气API端点
api_endpoints = [
    "https://api.qweather.com/v7/weather/7d",
    "https://devapi.qweather.com/v7/weather/7d",
]

for i, endpoint in enumerate(api_endpoints, 1):
    print(f"\n" + "=" * 100)
    print(f"📡 [{i}/{len(api_endpoints)}] 测试端点: {endpoint}")
    print("=" * 100)
    
    try:
        url = endpoint
        params = {
            "location": CITY_ID,
            "key": API_KEY
        }
        
        print(f"\n📦 请求参数: {params}")
        print(f"🔗 完整URL: {url}?location={CITY_ID}&key={API_KEY}")
        
        response = requests.get(url, params=params, timeout=20)
        
        print(f"\n✅ 响应状态码: {response.status_code}")
        print(f"📋 响应头: {dict(response.headers)}")
        
        print(f"\n📄 响应内容:")
        print(response.text)
        
        if response.status_code == 200:
            try:
                data = response.json()
                print(f"\n🔍 JSON解析结果:")
                print(json.dumps(data, indent=4, ensure_ascii=False))
                
                if data.get("code") == "200":
                    print(f"\n🎉 成功获取天气数据！")
                    print("📊 今天的天气:")
                    today = data["daily"][0]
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

print("\n" + "=" * 100)
print("📋 问题分析:")
print("=" * 100)
print("1. 检查和风天气开发者控制台的API Key状态")
print("2. 确认API Key是否有Web API访问权限")
print("3. 确认是否需要配置IP白名单")
print("4. 检查API Key是否是免费版还是商业版")
print("=" * 100)
print("\n💡 提示: 您可以登录 https://dev.qweather.com/ 检查:")
print("   - API Key的状态")
print("   - API Key的权限设置")
print("   - 是否有访问限制")
print("=" * 100)
