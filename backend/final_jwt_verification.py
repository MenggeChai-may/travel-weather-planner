#!/usr/bin/env python3
# 详细输出JWT所有组成部分，并修正SHA-256理解

import hashlib
import base64
import jwt
import time
import json

print("=" * 120)
print("🎯 修正SHA-256理解：完整PEM字符串计算")
print("=" * 120)

# 我们最开始的私钥和公钥
PRIVATE_KEY = """-----BEGIN PRIVATE KEY-----
MC4CAQAwBQYDK2VwBCIEIFRHx8diaBHnNfpzAuc/c2EAhOTYdQkuP+k/eQYcXHik
-----END PRIVATE KEY-----"""

PUBLIC_KEY_FULL_PEM = """-----BEGIN PUBLIC KEY-----
MCowBQYDK2VwAyEA/L7uCjBiJtIqcUWBKzFTdILB1xbSuGk/ErRxDU+EuZc=
-----END PUBLIC KEY-----"""

print(f"\n🔑 完整公钥PEM:")
print(repr(PUBLIC_KEY_FULL_PEM))

# 对完整PEM字符串计算SHA-256
sha256_full_pem = hashlib.sha256(PUBLIC_KEY_FULL_PEM.encode('utf-8')).hexdigest()
print(f"\n🔍 完整PEM字符串的SHA-256:")
print(f"   {sha256_full_pem}")

print(f"\n📋 用户提供的SHA-256:")
print(f"   fa9e726483bf99e6104c0165bdc2c00f5c1bf1bd7bc53d7fc17367511db75d9f")

if sha256_full_pem.lower() == "fa9e726483bf99e6104c0165bdc2c00f5c1bf1bd7bc53d7fc17367511db75d9f".lower():
    print(f"\n✅✅✅ 完美匹配！！！")
else:
    print(f"\n❌ 不匹配！")

print(f"\n{'='*120}")
print("🚀 生成JWT并输出所有组成部分")
print(f"{'='*120}")

# 构建header和payload
header = {
    "alg": "EdDSA",
    "kid": "C75DVWNUD6"
}

current_time = int(time.time())
payload = {
    "sub": "35KX2ABAWN",
    "iat": current_time - 30,
    "exp": current_time + 315360000
}

print(f"\n📋 Header:")
print(json.dumps(header, indent=4))

print(f"\n📋 Payload:")
print(json.dumps(payload, indent=4))

# Base64URL编码函数
def base64url_encode(data):
    if isinstance(data, dict):
        data = json.dumps(data, separators=(',', ':')).encode('utf-8')
    encoded = base64.urlsafe_b64encode(data).decode('utf-8')
    return encoded.rstrip('=')

header_b64 = base64url_encode(header)
payload_b64 = base64url_encode(payload)

print(f"\n📝 Header Base64URL:")
print(header_b64)

print(f"\n📝 Payload Base64URL:")
print(payload_b64)

# 生成完整JWT
jwt_token = jwt.encode(
    payload,
    PRIVATE_KEY,
    algorithm="EdDSA",
    headers=header
)

print(f"\n🎯 完整JWT Token:")
print(jwt_token)

# 拆分JWT
parts = jwt_token.split('.')
if len(parts) == 3:
    header_part, payload_part, signature_part = parts
    
    print(f"\n{'='*120}")
    print("📊 拆分后的各部分")
    print(f"{'='*120}")
    
    print(f"\n1️⃣  Header (Base64URL):")
    print(header_part)
    
    print(f"\n2️⃣  Payload (Base64URL):")
    print(payload_part)
    
    print(f"\n3️⃣  Signature (Base64URL):")
    print(signature_part)
    
    print(f"\n{'='*120}")
    print("🔍 解码验证")
    print(f"{'='*120}")
    
    # 解码header
    def decode_b64url(b64):
        padded = b64 + '=' * ((4 - len(b64) % 4) % 4)
        return base64.urlsafe_b64decode(padded)
    
    print(f"\n解码Header:")
    try:
        decoded_header = json.loads(decode_b64url(header_part).decode('utf-8'))
        print(json.dumps(decoded_header, indent=4))
    except Exception as e:
        print(f"  解码失败: {e}")
    
    print(f"\n解码Payload:")
    try:
        decoded_payload = json.loads(decode_b64url(payload_part).decode('utf-8'))
        print(json.dumps(decoded_payload, indent=4))
    except Exception as e:
        print(f"  解码失败: {e}")

print(f"\n{'='*120}")
