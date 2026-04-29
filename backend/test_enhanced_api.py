#!/usr/bin/env python3
# 测试增强版和风天气API

import requests
import time
import json

BASE_URL = "http://127.0.0.1:5000"

print("="*80)
print("🌤️ 测试增强版和风天气API")
print("="*80)

print(f"\n1️⃣ 检查服务状态...")
response = requests.get(f"{BASE_URL}/api/status")
print(f"✅ 响应状态码: {response.status_code}")
status_data = response.json()
print(f"📊 配置: {json.dumps(status_data, ensure_ascii=False, indent=2)}")

print(f"\n2️⃣ 测试调试端点...")
response = requests.get(f"{BASE_URL}/api/debug")
print(f"✅ 响应状态码: {response.status_code}")
debug_data = response.json()
print(f"🔑 JWT Token已生成: {debug_data.get('jwt_token', 'N/A')[:50]}...")

print(f"\n3️⃣ 请求上海天气...")
location = "上海"
response = requests.get(f"{BASE_URL}/api/weather/7d?location={location}")
print(f"✅ 响应状态码: {response.status_code}")
weather_data = response.json()

print(f"\n📊 天气数据:")
print(f"   data_source: {weather_data.get('data_source')}")
print(f"   成功: {weather_data.get('code') == '200'}")

if weather_data.get('data_source') == 'hefeng':
    print(f"\n🎉 真实API调用成功！")
elif weather_data.get('data_source') == 'mock':
    print(f"\n⚠️ 使用了Mock数据")
    print(f"   警告信息: {weather_data.get('warning')}")

print(f"\n{'='*80}")

import json
