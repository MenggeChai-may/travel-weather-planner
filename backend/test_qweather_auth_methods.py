#!/usr/bin/env python3
# 测试和风天气API的多种认证方式

import requests
import json

HEFENG_KEY = "3b23528096d347b9ade4a0db934c8d24"
LOCATION_ID = "101020100"  # 上海

print("=" * 100)
print("🔍 和风天气API认证方式测试")
print("=" * 100)

# 方式1: URL参数 (key参数) - 很多免费版本用这种
print("\n" + "=" * 100)
print("1️⃣  方式1: URL参数 (key参数) - 免费版常用")
print("=" * 100)

url1 = "https://api.qweather.com/v7/weather/7d"
params1 = {
    "location": LOCATION_ID,
    "key": HEFENG_KEY
}

print(f"📡 请求URL: {url1}")
print(f"📦 参数: {params1}")

try:
    response1 = requests.get(url1, params=params1, timeout=15)
    print(f"\n✅ 响应状态码: {response1.status_code}")
    print(f"📋 响应头: {dict(response1.headers)}")
    print(f"\n📄 响应内容:")
    print(response1.text)
    
    if response1.status_code == 200:
        data = response1.json()
        print(f"\n🔍 格式化JSON:")
        print(json.dumps(data, indent=4, ensure_ascii=False))
        
        if data.get("code") == "200":
            print("\n🎉 方式1成功！")
            
except Exception as e:
    print(f"\n❌ 请求失败: {e}")
    import traceback
    traceback.print_exc()

# 方式2: JWT Bearer Token
print("\n" + "=" * 100)
print("2️⃣  方式2: JWT Bearer Token - 方式1失败时再试")
print("=" * 100)

print("💡 提示: 如果需要ED25519 JWT认证，通常需要:")
print("   1. 在和风天气控制台获取公钥/私钥对")
print("   2. 使用私钥签名生成JWT Token")
print("   3. 在请求头中使用: Authorization: Bearer <JWT_Token>")
print("\n   请先检查您的和风天气控制台，确认您的API类型！")
print("=" * 100)
