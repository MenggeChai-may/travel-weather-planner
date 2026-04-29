#!/usr/bin/env python3
# 测试不同的API Host

import requests
import jwt
import time

print("=" * 120)
print("🧪 测试两个可能的API Host")
print("=" * 120)

PRIVATE_KEY = """-----BEGIN PRIVATE KEY-----
MC4CAQAwBQYDK2VwBCIEIFRHx8diaBHnNfpzAuc/c2EAhOTYdQkuP+k/eQYcXHik
-----END PRIVATE KEY-----"""

KID = "C75DVWNUD6"
SUB = "35KX2ABAWN"
LOCATION_ID = "101020100"

# 生成JWT
header = {
    "alg": "EdDSA",
    "kid": KID
}

current_time = int(time.time())
payload = {
    "sub": SUB,
    "iat": current_time - 30,
    "exp": current_time + 315360000
}

jwt_token = jwt.encode(
    payload,
    PRIVATE_KEY,
    algorithm="EdDSA",
    headers=header
)

print(f"\n🎯 JWT Token:")
print(jwt_token)

# 测试1: je359gfj22.re.qweatherapi.com
print(f"\n{'='*120}")
print("1️⃣  测试 je359gfj22.re.qweatherapi.com")
print(f"{'='*120}")

url1 = "https://je359gfj22.re.qweatherapi.com/v7/weather/7d"
headers = {
    "Authorization": f"Bearer {jwt_token}",
    "Accept": "application/json"
}
params = {"location": LOCATION_ID}

try:
    response = requests.get(url1, params=params, headers=headers, timeout=15)
    print(f"\n✅ 状态码: {response.status_code}")
    print(f"响应: {response.text}")
except Exception as e:
    print(f"\n❌ 异常: {e}")

# 测试2: api.qweather.com
print(f"\n{'='*120}")
print("2️⃣  测试 api.qweather.com")
print(f"{'='*120}")

url2 = "https://api.qweather.com/v7/weather/7d"

try:
    response = requests.get(url2, params=params, headers=headers, timeout=15)
    print(f"\n✅ 状态码: {response.status_code}")
    print(f"响应: {response.text}")
except Exception as e:
    print(f"\n❌ 异常: {e}")

print(f"\n{'='*120}")
