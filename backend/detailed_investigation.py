#!/usr/bin/env python3
# 详细梳理所有可能的密钥组合

import hashlib
import base64
import jwt
import time
import requests
from cryptography.hazmat.primitives import serialization

print("=" * 120)
print("🔍 详细梳理所有可能的密钥组合")
print("=" * 120)

# 1. 我们最开始的私钥
print("\n" + "=" * 120)
print("1️⃣  我们最开始的私钥 & 公钥")
print("=" * 120)

PRIVATE_KEY_1 = """-----BEGIN PRIVATE KEY-----
MC4CAQAwBQYDK2VwBCIEIFRHx8diaBHnNfpzAuc/c2EAhOTYdQkuP+k/eQYcXHik
-----END PRIVATE KEY-----"""

private_key_1 = serialization.load_pem_private_key(PRIVATE_KEY_1.encode('utf-8'), password=None)
public_key_1 = private_key_1.public_key()

public_key_1_pem = public_key_1.public_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PublicFormat.SubjectPublicKeyInfo
)

print(f"\n私钥:")
print(PRIVATE_KEY_1)

print(f"\n对应的公钥:")
print(public_key_1_pem.decode('utf-8'))

# 2. 您上传的公钥
print("\n" + "=" * 120)
print("2️⃣  您上传的公钥 (从 ed25519-public.pem)")
print("=" * 120)

PUBLIC_KEY_YOU_UPLOADED = """-----BEGIN PUBLIC KEY-----
MCowBQYDK2VwAyEA/5wsNdOSGDR6mp6vMp6SJIxsuybE/Clgq2pHFan1cJc=
-----END PUBLIC KEY-----"""

print(f"\n{PUBLIC_KEY_YOU_UPLOADED}")

# 3. 比较SHA-256指纹
print("\n" + "=" * 120)
print("3️⃣  SHA-256指纹对比")
print("=" * 120)

def get_sha256(public_key):
    der = public_key.public_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    )
    return hashlib.sha256(der).hexdigest()

sha256_1 = get_sha256(public_key_1)

try:
    public_key_you = serialization.load_pem_public_key(PUBLIC_KEY_YOU_UPLOADED.encode('utf-8'))
    sha256_you = get_sha256(public_key_you)
except:
    sha256_you = "无法加载"

print(f"\n🔑 最开始的公钥SHA-256:")
print(f"   {sha256_1}")

print(f"\n📋 您上传的公钥SHA-256:")
print(f"   {sha256_you}")

print(f"\n⚠️  注意：用户截图中的SHA-256是:")
print(f"   fa9e726483bf99e6104c0165bdc2c00f5c1bf1bd7bc53d7fc17367511db75d9f")

print("\n" + "=" * 120)
print("4️⃣  用最开始的私钥 + 新的凭据ID 重新测试")
print("=" * 120)

NEW_KID = "TM58GQJ2U2"
SUB = "35KX2ABAWN"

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
    PRIVATE_KEY_1,
    algorithm="EdDSA",
    headers=header
)

print(f"\n🎯 用最开始的私钥 + 新凭据ID 生成的JWT:")
print(jwt_token)

# 测试API
print(f"\n📡 测试API调用...")

url = "https://je359gfj22.re.qweatherapi.com/v7/weather/7d"
headers = {
    "Authorization": f"Bearer {jwt_token}",
    "Accept": "application/json"
}
params = {"location": "101020100"}

try:
    response = requests.get(url, params=params, headers=headers, timeout=15)
    print(f"\n✅ 状态码: {response.status_code}")
    print(f"\n📄 响应: {response.text}")
except Exception as e:
    print(f"\n❌ 异常: {e}")

print(f"\n" + "=" * 120)
print("📋 请您核对一下：")
print(f"   1. 和风天气控制台显示的SHA-256是多少？")
print(f"   2. 您上传的公钥内容具体是什么？")
print(f"=" * 120)
