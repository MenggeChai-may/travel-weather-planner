#!/usr/bin/env python3
# 验证当前私钥对应的公钥SHA256是否等于目标

import hashlib
from cryptography.hazmat.primitives import serialization

print("=" * 120)
print("🔍 验证私钥与公钥是否配对！")
print("=" * 120)

# 当前私钥
PRIVATE_KEY = """-----BEGIN PRIVATE KEY-----
MC4CAQAwBQYDK2VwBCIEIFRHx8diaBHnNfpzAuc/c2EAhOTYdQkuP+k/eQYcXHik
-----END PRIVATE KEY-----"""

print("当前私钥:")
print(PRIVATE_KEY)

private_key = serialization.load_pem_private_key(PRIVATE_KEY.encode('utf-8'), password=None)
public_key = private_key.public_key()

# 输出私钥对应的公钥
public_key_pem = public_key.public_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PublicFormat.SubjectPublicKeyInfo
)

print(f"\n\n私钥对应的公钥:")
print(public_key_pem.decode('utf-8'))

# 计算SHA256
sha256 = hashlib.sha256(public_key_pem).hexdigest()
target_sha = "fa9e726483bf99e6104c0165bdc2c00f5c1bf1bd7bc53d7fc17367511db75d9f"

print(f"\n私钥对应的公钥SHA-256: {sha256}")
print(f"目标SHA-256:            {target_sha}")

print(f"\n{'='*120}")
if sha256 == target_sha:
    print("✅✅✅ 完美配对！私钥和公钥一致！")
else:
    print("❌❌❌ 不配对！！！我们的私钥和您上传的公钥不是一对！")
print(f"{'='*120}")
