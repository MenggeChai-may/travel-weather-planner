#!/usr/bin/env python3
# 严格按照用户要求输出JWT各部分

import json
import base64
import time
from cryptography.hazmat.primitives import serialization

print("=" * 120)
print("🎯 严格输出JWT各组成部分")
print("=" * 120)

# 使用的私钥和配置
PRIVATE_KEY = """-----BEGIN PRIVATE KEY-----
MC4CAQAwBQYDK2VwBCIEIFRHx8diaBHnNfpzAuc/c2EAhOTYdQkuP+k/eQYcXHik
-----END PRIVATE KEY-----"""

KID = "C75DVWNUD6"
SUB = "35KX2ABAWN"

print(f"\n{'='*120}")
print("📋 1. Header")
print(f"{'='*120}")

header = {
    "alg": "EdDSA",
    "kid": KID
}

print(f"\nHeader内容（JSON）:")
print(json.dumps(header, indent=4, ensure_ascii=False))

print(f"\n{'='*120}")
print("📋 2. Payload")
print(f"{'='*120}")

current_time = int(time.time())
payload = {
    "sub": SUB,
    "iat": current_time - 30,
    "exp": current_time + 315360000
}

print(f"\nPayload内容（JSON）:")
print(json.dumps(payload, indent=4, ensure_ascii=False))

print(f"\n{'='*120}")
print("📝 3. Header Base64URL")
print(f"{'='*120}")

def base64url_encode(data):
    if isinstance(data, dict):
        data = json.dumps(data, separators=(',', ':')).encode('utf-8')
    encoded = base64.urlsafe_b64encode(data).decode('utf-8')
    return encoded.rstrip('=')

header_b64 = base64url_encode(header)
print(f"\n{header_b64}")

print(f"\n{'='*120}")
print("📝 4. Payload Base64URL")
print(f"{'='*120}")

payload_b64 = base64url_encode(payload)
print(f"\n{payload_b64}")

print(f"\n{'='*120}")
print("🔑 5. 签名和Signature Base64URL")
print(f"{'='*120}")

# 签名
private_key = serialization.load_pem_private_key(PRIVATE_KEY.encode('utf-8'), password=None)
message = f"{header_b64}.{payload_b64}".encode('utf-8')
signature = private_key.sign(message)
signature_b64 = base64url_encode(signature)

print(f"\n待签名消息:")
print(repr(message))

print(f"\n原始签名字节:")
print(repr(signature))

print(f"\nSignature Base64URL:")
print(signature_b64)

print(f"\n{'='*120}")
print("🎯 6. 完整JWT Token")
print(f"{'='*120}")

jwt_token = f"{header_b64}.{payload_b64}.{signature_b64}"
print(f"\n{jwt_token}")

print(f"\n{'='*120}")
