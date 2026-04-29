#!/usr/bin/env python3
# 使用新的凭据ID TM58GQJ2U2 重新生成JWT并测试

import requests
import jwt
import time
import json

print("=" * 120)
print("🚀 使用新的凭据ID TM58GQJ2U2")
print("=" * 120)

# 配置
PRIVATE_KEY = """-----BEGIN PRIVATE KEY-----
MC4CAQAwBQYDK2VwBCIEIGHjOYxD1gZk/vlX4ZCgkBvBdntvoii6IGkOFN40643j
-----END PRIVATE KEY-----"""

NEW_KID = "TM58GQJ2U2"  # 新的凭据ID
SUB = "35KX2ABAWN"     # 项目ID
API_HOST = "je359gfj22.re.qweatherapi.com"
LOCATION_ID = "101020100"  # 上海

print(f"\n📋 配置:")
print(f"   新凭据ID (kid): {NEW_KID}")
print(f"   项目ID (sub): {SUB}")
print(f"   API Host: {API_HOST}")

# 1. 生成JWT
print("\n" + "=" * 120)
print("1️⃣  生成新的JWT Token")
print("=" * 120)

header = {
    "alg": "EdDSA",
    "kid": NEW_KID
}

current_time = int(time.time())
payload = {
    "sub": SUB,
    "iat": current_time - 30,
    "exp": current_time + 315360000  # 10年
}

jwt_token = jwt.encode(
    payload,
    PRIVATE_KEY,
    algorithm="EdDSA",
    headers=header
)

print(f"\n✅ JWT Token生成成功！")
print(f"\n🎯 新的JWT Token:")
print(jwt_token)

# 2. 测试API
print("\n" + "=" * 120)
print("2️⃣  测试API调用")
print("=" * 120)

url = f"https://{API_HOST}/v7/weather/7d"
headers = {
    "Authorization": f"Bearer {jwt_token}",
    "Accept": "application/json"
}
params = {"location": LOCATION_ID}

print(f"\n📡 发送请求...")

try:
    response = requests.get(url, params=params, headers=headers, timeout=15)
    
    print(f"\n✅ 响应状态码: {response.status_code}")
    print(f"\n📄 响应内容:")
    print(response.text)
    
    if response.status_code == 200:
        try:
            data = response.json()
            if data.get("code") == "200":
                print(f"\n🎉 和风天气API调用成功！！！")
                print(f"\n📊 天气数据:")
                for day in data.get("daily", []):
                    print(f"   {day['fxDate']}: {day['textDay']}, {day['tempMin']}°C ~ {day['tempMax']}°C")
                
                # 保存成功的Token
                with open("success_jwt_token.txt", "w") as f:
                    f.write(jwt_token)
                
                print(f"\n✅ Token已保存到: success_jwt_token.txt")
            else:
                print(f"\n⚠️ API返回错误码: {data.get('code')}")
                
        except Exception as e:
            print(f"\n❌ JSON解析失败: {e}")
    
    else:
        print(f"\n❌ HTTP错误: {response.status_code}")
        
except Exception as e:
    print(f"\n❌ 异常: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 120)
