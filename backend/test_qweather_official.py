#!/usr/bin/env python3
# 和风天气API测试 - 按照官方文档规范

import requests
import json

# 按照官方文档规范配置
HEFENG_TOKEN = "3b23528096d347b9ade4a0db934c8d24"
LOCATION_ID = "101020100"  # 上海
DAYS = "7d"

print("=" * 100)
print("🔍 和风天气API测试 - 按照官方文档规范")
print("=" * 100)
print(f"📅 测试时间: {__import__('datetime').datetime.now()}")
print("=" * 100)

# 按照官方文档规范构建请求
print("\n" + "=" * 100)
print("📋 请求信息")
print("=" * 100)

# 请求路径: /v7/weather/{days}
url = f"https://api.qweather.com/v7/weather/{DAYS}"

# 请求头: Authorization: Bearer your_token
headers = {
    "Authorization": f"Bearer {HEFENG_TOKEN}",
    "Accept": "application/json"
}

# 查询参数: location
params = {
    "location": LOCATION_ID
}

print(f"📡 请求方法: GET")
print(f"🔗 请求URL: {url}")
print(f"📦 查询参数: {params}")
print(f"🔑 请求头: {json.dumps(headers, indent=2)}")
print(f"\n📝 curl命令示例:")
print(f"curl -X GET --compressed \\\n  -H 'Authorization: Bearer {HEFENG_TOKEN}' \\\n  '{url}?location={LOCATION_ID}'")

# 执行请求
print("\n" + "=" * 100)
print("🚀 执行请求")
print("=" * 100)

try:
    print("\n⏳ 正在发送请求...")
    response = requests.get(url, params=params, headers=headers, timeout=15)
    
    print(f"\n✅ 请求完成")
    print(f"📊 响应状态码: {response.status_code}")
    print(f"📋 响应头: {json.dumps(dict(response.headers), indent=2)}")
    
    print("\n" + "=" * 100)
    print("📄 响应内容")
    print("=" * 100)
    
    print(f"📝 原始响应:")
    print(response.text)
    
    if response.status_code == 200:
        try:
            data = response.json()
            print(f"\n🔍 JSON格式化响应:")
            print(json.dumps(data, indent=4, ensure_ascii=False))
            
            if data.get("code") == "200":
                print("\n🎉 API调用成功！")
                print("\n📊 天气数据:")
                for day in data.get("daily", []):
                    print(f"   {day['fxDate']}: {day['textDay']}, {day['tempMin']}°C ~ {day['tempMax']}°C")
            else:
                print(f"\n⚠️ API返回错误码: {data.get('code')}")
                if "error" in data:
                    print(f"❌ 错误信息: {data['error'].get('message', '')}")
                    
        except Exception as e:
            print(f"\n❌ JSON解析失败: {e}")
            
except requests.exceptions.Timeout:
    print(f"\n❌ 请求超时")
except requests.exceptions.ConnectionError:
    print(f"\n❌ 网络连接错误")
except Exception as e:
    print(f"\n❌ 请求失败: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 100)
print("📋 问题排查指南")
print("=" * 100)
print("如果API调用失败，请检查:")
print("1. Token是否正确")
print("2. Token是否有访问权限")
print("3. LocationID是否正确")
print("4. 是否需要配置IP白名单")
print("5. 网络是否可以访问api.qweather.com")
print("=" * 100)
