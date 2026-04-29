#!/usr/bin/env python3
# 使用新的凭据ID C75DVWNUD6 测试和风天气API

import requests
import jwt
import time
import json
import hashlib
from cryptography.hazmat.primitives import serialization

print("=" * 120)
print("🚀 使用新凭据ID C75DVWNUD6 测试")
print("=" * 120)

# 我们最开始的私钥
PRIVATE_KEY = """-----BEGIN PRIVATE KEY-----
MC4CAQAwBQYDK2VwBCIEIFRHx8diaBHnNfpzAuc/c2EAhOTYdQkuP+k/eQYcXHik
-----END PRIVATE KEY-----"""

NEW_KID = "C75DVWNUD6"  # 新的凭据ID
SUB = "35KX2ABAWN"
API_HOST = "je359gfj22.re.qweatherapi.com"
LOCATION_ID = "101020100"  # 上海

# 验证公钥SHA-256是否匹配用户提供的
print("\n" + "=" * 120)
print("1️⃣  验证公钥SHA-256")
print("=" * 120)

private_key = serialization.load_pem_private_key(PRIVATE_KEY.encode('utf-8'), password=None)
public_key = private_key.public_key()

der_bytes = public_key.public_bytes(
    encoding=serialization.Encoding.DER,
    format=serialization.PublicFormat.SubjectPublicKeyInfo
)
sha256_hash = hashlib.sha256(der_bytes).hexdigest()

print(f"\n🔑 私钥对应公钥的SHA-256:")
print(f"   {sha256_hash}")

print(f"\n📋 用户提供的SHA-256:")
print(f"   fa9e726483bf99e6104c0165bdc2c00f5c1bf1bd7bc53d7fc17367511db75d9f")

if sha256_hash.lower() == "fa9e726483bf99e6104c0165bdc2c00f5c1bf1bd7bc53d7fc17367511db75d9f".lower():
    print("\n✅✅✅ SHA-256指纹匹配！！！")
else:
    print("\n❌ 不匹配！")

# 生成JWT
print("\n" + "=" * 120)
print("2️⃣  生成JWT Token")
print("=" * 120)

header = {
    "alg": "EdDSA",
    "kid": NEW_KID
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

# 测试API
print("\n" + "=" * 120)
print("3️⃣  测试和风天气API")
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
                print(f"\n🎉🎉🎉 和风天气API调用成功！！！")
                print(f"\n📊 天气数据:")
                for day in data.get("daily", []):
                    print(f"   {day['fxDate']}: {day['textDay']}, {day['tempMin']}°C ~ {day['tempMax']}°C")
                
                # 更新后端代码
                print(f"\n{'='*120}")
                print("🚀 更新后端代码！")
                print(f"{'='*120}")
                
                update_backend_code(jwt_token, NEW_KID)
                
            else:
                print(f"\n⚠️ API返回错误码: {data.get('code')}")
                
        except Exception as e:
            print(f"\n❌ JSON解析失败: {e}")
            
except Exception as e:
    print(f"\n❌ 异常: {e}")
    import traceback
    traceback.print_exc()

def update_backend_code(jwt_token, kid):
    """更新后端代码配置"""
    print(f"\n📝 更新后端配置...")
    
    # 读取当前app.py
    with open("app.py", "r") as f:
        content = f.read()
    
    # 更新配置
    content = content.replace("'kid': 'CJ59BRBWA7'", f"'kid': '{kid}'")
    
    with open("app.py", "w") as f:
        f.write(content)
    
    print(f"✅ 后端代码已更新！")
    print(f"   - 凭据ID已更新为: {kid}")
    
    # 保存成功的Token
    with open("working_jwt_token.txt", "w") as f:
        f.write(jwt_token)
    
    print(f"✅ JWT Token已保存到: working_jwt_token.txt")

print(f"\n{'='*120}")
