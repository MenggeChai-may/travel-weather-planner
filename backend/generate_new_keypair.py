#!/usr/bin/env python3
# 重新生成完整的ED25519密钥对，并用它们生成JWT

import hashlib
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ed25519
import jwt
import time
import json

print("=" * 120)
print("🔐 重新生成完整的ED25519密钥对")
print("=" * 120)

# 1. 生成私钥
print("\n" + "=" * 120)
print("1️⃣  生成私钥")
print("=" * 120)

private_key = ed25519.Ed25519PrivateKey.generate()

# 序列化为PEM格式
private_key_pem = private_key.private_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PrivateFormat.PKCS8,
    encryption_algorithm=serialization.NoEncryption()
)

print(f"\n✅ 私钥生成成功！")
print(f"\n🔑 私钥 (PEM):")
print(private_key_pem.decode('utf-8'))

# 2. 获取公钥
print("\n" + "=" * 120)
print("2️⃣  获取公钥")
print("=" * 120)

public_key = private_key.public_key()
public_key_pem = public_key.public_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PublicFormat.SubjectPublicKeyInfo
)

print(f"\n✅ 公钥生成成功！")
print(f"\n🔐 公钥 (PEM) - **请把这个上传到和风天气控制台！**")
print("=" * 120)
print(public_key_pem.decode('utf-8'))
print("=" * 120)

# 3. 计算公钥的SHA-256指纹
print("\n" + "=" * 120)
print("3️⃣  计算公钥SHA-256指纹")
print("=" * 120)

der_bytes = public_key.public_bytes(
    encoding=serialization.Encoding.DER,
    format=serialization.PublicFormat.SubjectPublicKeyInfo
)
sha256_hash = hashlib.sha256(der_bytes).hexdigest()

print(f"\n🔍 SHA-256指纹:")
print(f"   {sha256_hash}")

print(f"\n💡 上传到和风天气控制台后，请核对指纹是否一致！")

# 4. 生成JWT Token
print("\n" + "=" * 120)
print("4️⃣  生成JWT Token")
print("=" * 120)

header = {
    "alg": "EdDSA",
    "kid": "CJ59BRBWA7"  # 使用和之前相同的凭据ID
}

current_time = int(time.time())
payload = {
    "sub": "35KX2ABAWN",  # 使用和之前相同的项目ID
    "iat": current_time - 30,
    "exp": current_time + 315360000  # 10年
}

jwt_token = jwt.encode(
    payload,
    private_key_pem,
    algorithm="EdDSA",
    headers=header
)

print(f"\n✅ JWT Token生成成功！")
print(f"\n🎯 完整的JWT Token:")
print(jwt_token)

# 5. 保存到文件
print("\n" + "=" * 120)
print("5️⃣  保存密钥")
print("=" * 120)

with open("new_private_key.pem", "wb") as f:
    f.write(private_key_pem)
    print(f"\n✅ 私钥已保存到: new_private_key.pem")

with open("new_public_key.pem", "wb") as f:
    f.write(public_key_pem)
    print(f"✅ 公钥已保存到: new_public_key.pem")

with open("new_jwt_token.txt", "w") as f:
    f.write(jwt_token)
    print(f"✅ JWT Token已保存到: new_jwt_token.txt")

print("\n" + "=" * 120)
print("🎉 操作完成！")
print("=" * 120)
print("\n📋 接下来请执行:")
print("   1. 复制上面的公钥 (new_public_key.pem 的内容)")
print("   2. 登录和风天气控制台，更新公钥 (替换旧的)")
print("   3. 核对SHA-256指纹是否一致！")
print("   4. 公钥更新完成后告诉我，我将更新后端代码中的私钥")
print("=" * 120)

# 让我们也验证一下
print(f"\n📋 汇总:")
print(f"   项目ID (sub): 35KX2ABAWN")
print(f"   凭据ID (kid): CJ59BRBWA7")
print(f"   API Host: je359gfj22.re.qweatherapi.com")
print(f"   SHA-256: {sha256_hash}")
