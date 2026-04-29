#!/usr/bin/env python3
# 用找到的 ed25519-private.pem 验证！

import hashlib
import jwt
import time
import requests
from cryptography.hazmat.primitives import serialization

print("=" * 120)
print("🎯 用找到的 ed25519-private.pem 验证！")
print("=" * 120)

PRIVATE_KEY_PATH = "/Users/bytedance/Documents/trae_projects/learn_first/backend/ed25519-private.pem"

# 加载私钥
with open(PRIVATE_KEY_PATH, 'r') as f:
    private_key_pem = f.read()

print(f"\n✅ 加载私钥成功！")
print(f"\n🔑 私钥内容:")
print(private_key_pem)

private_key = serialization.load_pem_private_key(private_key_pem.encode('utf-8'), password=None)
public_key = private_key.public_key()

# 获取公钥PEM
public_key_pem = public_key.public_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PublicFormat.SubjectPublicKeyInfo
)

print(f"\n🔐 对应的公钥:")
print(public_key_pem.decode('utf-8'))

# 计算SHA-256指纹
der_bytes = public_key.public_bytes(
    encoding=serialization.Encoding.DER,
    format=serialization.PublicFormat.SubjectPublicKeyInfo
)
sha256_hash = hashlib.sha256(der_bytes).hexdigest()

print(f"\n🔍 SHA-256指纹:")
print(f"   {sha256_hash}")

print(f"\n📋 您提供的SHA-256:")
print(f"   3ac5be841c88c861729f5388cc3494410b8de718e139f2259c68a5713c8446fc")

print(f"\n{'='*120}")
if sha256_hash.lower() == "3ac5be841c88c861729f5388cc3494410b8de718e139f2259c68a5713c8446fc".lower():
    print("✅ 完美匹配！！！")
else:
    print("❌ 不匹配！")

print(f"\n{'='*120}")
print("🚀 现在生成JWT并测试API！")
print(f"{'='*120}")

NEW_KID = "TM58GQJ2U2"  # 新的凭据ID
SUB = "35KX2ABAWN"
API_HOST = "je359gfj22.re.qweatherapi.com"
LOCATION_ID = "101020100"  # 上海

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
    private_key_pem,
    algorithm="EdDSA",
    headers=header
)

print(f"\n🎯 生成的JWT Token:")
print(jwt_token)

# 测试API
print(f"\n📡 发送请求到和风天气API...")

url = f"https://{API_HOST}/v7/weather/7d"
headers = {
    "Authorization": f"Bearer {jwt_token}",
    "Accept": "application/json"
}
params = {"location": LOCATION_ID}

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
                
                print(f"\n✅ 太好了！现在我们更新后端代码！")
            else:
                print(f"\n⚠️ API返回错误码: {data.get('code')}")
        except Exception as e:
            print(f"\n❌ JSON解析失败: {e}")
except Exception as e:
    print(f"\n❌ 异常: {e}")
    import traceback
    traceback.print_exc()

print(f"\n{'='*120}")
