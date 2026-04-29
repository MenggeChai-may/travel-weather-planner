#!/usr/bin/env python3
# 按正确URL调用！

import requests
import json
import jwt
import time

print("=" * 120)
print("🚀 正确URL调用和风天气API")
print("=" * 120)

# 配置
PRIVATE_KEY = """-----BEGIN PRIVATE KEY-----
MC4CAQAwBQYDK2VwBCIEIFRHx8diaBHnNfpzAuc/c2EAhOTYdQkuP+k/eQYcXHik
-----END PRIVATE KEY-----"""

KID = "C75DVWNUD6"
SUB = "35KX2ABAWN"
API_HOST = "je359gfj22.re.qweatherapi.com"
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

print(f"\n🎯 完整JWT Token:")
print(jwt_token)

# 正确调用！
print(f"\n{'='*120}")
print("🚀 按正确curl命令格式调用")
print(f"{'='*120}")

url = f"https://{API_HOST}/v7/weather/7d"
headers = {
    "Authorization": f"Bearer {jwt_token}",
    "Accept": "application/json"
}
params = {"location": LOCATION_ID}

print(f"\n📝 curl命令:")
print(f"\ncurl -X GET --compressed \\\n  -H 'Authorization: Bearer {jwt_token}' \\\n  '{url}?location={LOCATION_ID}")

print(f"\n📡 发送请求...")

try:
    response = requests.get(url, params=params, headers=headers, timeout=15)
    
    print(f"\n✅ 响应状态码: {response.status_code}")
    print(f"\n📄 响应内容:")
    print(response.text)
    
    if response.status_code == 200:
        data = response.json()
        if data.get("code") == "200":
            print(f"\n🎉🎉🎉 和风天气API调用成功！！！")
            print(f"\n📊 天气数据:")
            for day in data.get("daily", []):
                print(f"   {day['fxDate']}: {day['textDay']}, {day['tempMin']}°C ~ {day['tempMax']}°C")
            
            print(f"\n🚀 更新后端配置！")
            update_backend(KID)
        else:
            print(f"\n⚠️ API返回错误码: {data.get('code')}")
            
except Exception as e:
    print(f"\n❌ 异常: {e}")
    import traceback
    traceback.print_exc()

def update_backend(kid):
    """更新后端"""
    print(f"\n📝 更新后端代码 app.py...")
    
    with open("app.py", "r") as f:
        content = f.read()
    
    content = content.replace("'kid': 'CJ59BRBWA7'", f"'kid': '{kid}'")
    content = content.replace("'enabled': False", "'enabled': True")
    
    with open("app.py", "w") as f:
        f.write(content)
    
    print(f"✅ 后端已更新！")

print(f"\n{'='*120}")
