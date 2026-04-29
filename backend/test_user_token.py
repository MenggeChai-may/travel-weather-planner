#!/usr/bin/env python3
# 直接使用您之前提供的示例token测试

import requests
import json

# 您之前提供的示例JWT Token
JWT_TOKEN = "eyJhbGciOiJFZERTQSIsImtpZCI6IkNKNTlCUkJXQTciLCJ0eXAiOiJKV1QifQ.eyJzdWIiOiIzNUtYMkFCQVdOIiwiaWF0IjoxNzc3MzYzODYzLCJleHAiOjIwOTI3MjM4OTN9.7c_gY20rDzhmuLLUsWzdJ3sGDyobvUqGyQJGUnFqEhT_D_lQzqlSWA32PByJiAiMN_FXUEeTtVqJgEhVFj2DCQ"

# API配置
LOCATION_ID = "101020100"  # 上海
DAYS = "7d"

print("="*120)
print("🚀 使用您提供的示例Token测试")
print("="*120)

# 测试1 - 用 je359gfj22.re.qweatherapi.com
print("\n" + "="*120)
print("1️⃣  测试 je359gfj22.re.qweatherapi.com")
print("="*120)

url1 = f"https://je359gfj22.re.qweatherapi.com/v7/weather/{DAYS}"
headers = {
    "Authorization": f"Bearer {JWT_TOKEN}",
    "Accept": "application/json"
}
params = {"location": LOCATION_ID}

print(f"\n📡 请求信息:")
print(f"   URL: {url1}")
print(f"   Token: {JWT_TOKEN[:80]}...")

try:
    response = requests.get(url1, params=params, headers=headers, timeout=15)
    print(f"\n✅ 状态码: {response.status_code}")
    print(f"\n📄 响应: {response.text}")
except Exception as e:
    print(f"\n❌ 异常: {e}")

# 测试2 - 用 api.qweather.com
print("\n" + "="*120)
print("2️⃣  测试 api.qweather.com")
print("="*120)

url2 = f"https://api.qweather.com/v7/weather/{DAYS}"

try:
    response = requests.get(url2, params=params, headers=headers, timeout=15)
    print(f"\n✅ 状态码: {response.status_code}")
    print(f"\n📄 响应: {response.text}")
except Exception as e:
    print(f"\n❌ 异常: {e}")

print("\n" + "="*120)
