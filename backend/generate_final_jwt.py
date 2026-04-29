#!/usr/bin/env python3
# 按照指定规范生成和风天气JWT Token

import json
import time
import base64
import jwt

print("=" * 100)
print("🔐 生成和风天气JWT Token (按指定规范)")
print("=" * 100)

# 1. 私钥配置
PRIVATE_KEY = """-----BEGIN PRIVATE KEY-----
MC4CAQAwBQYDK2VwBCIEIFRHx8diaBHnNfpzAuc/c2EAhOTYdQkuP+k/eQYcXHik
-----END PRIVATE KEY-----"""

print("\n📋 使用的私钥:")
print(PRIVATE_KEY)

# 2. 构建Header
print("\n" + "=" * 100)
print("1️⃣  构建Header")
print("=" * 100)

header = {
    "alg": "EdDSA",
    "kid": "CJ59BRBWA7"
}

print(f"\n📋 Header内容:")
print(json.dumps(header, indent=4, ensure_ascii=False))

# 3. 构建Payload
print("\n" + "=" * 100)
print("2️⃣  构建Payload")
print("=" * 100)

current_time = int(time.time())

payload = {
    "sub": "35KX2ABAWN",
    "iat": current_time - 30,  # 当前时间减30秒
    "exp": current_time + 315360000  # 当前时间加10年(365*10*86400)
}

print(f"\n📋 当前Unix时间戳: {current_time}")
print(f"📋 iat (签发时间): {payload['iat']}")
print(f"📋 exp (过期时间): {payload['exp']}")
print(f"\n📋 Payload内容:")
print(json.dumps(payload, indent=4, ensure_ascii=False))

# 4. Base64URL编码函数 (不带填充)
def base64url_encode(data):
    """Base64URL编码，不带填充字符"""
    if isinstance(data, str):
        data = data.encode('utf-8')
    
    encoded = base64.urlsafe_b64encode(data).decode('utf-8')
    # 移除填充字符'='
    return encoded.rstrip('=')

# 手动编码各部分
header_json = json.dumps(header, separators=(',', ':')).encode('utf-8')
header_b64 = base64url_encode(header_json)

payload_json = json.dumps(payload, separators=(',', ':')).encode('utf-8')
payload_b64 = base64url_encode(payload_json)

print("\n" + "=" * 100)
print("3️⃣  Base64URL编码")
print("=" * 100)

print(f"\n📋 Header Base64URL:")
print(header_b64)
print(f"\n📋 Payload Base64URL:")
print(payload_b64)

# 5. 生成签名和Token
print("\n" + "=" * 100)
print("4️⃣  生成签名和Token")
print("=" * 100)

try:
    # 使用PyJWT生成完整Token
    jwt_token = jwt.encode(
        payload,
        PRIVATE_KEY,
        algorithm="EdDSA",
        headers=header
    )
    
    print(f"\n✅ JWT Token生成成功!")
    print(f"\n📋 完整的JWT Token:")
    print(jwt_token)
    
    # 验证Token
    print("\n" + "=" * 100)
    print("5️⃣  验证Token")
    print("=" * 100)
    
    # 解析Token各部分
    parts = jwt_token.split('.')
    if len(parts) == 3:
        header_part, payload_part, signature_part = parts
        
        print(f"\n📋 Token各部分:")
        print(f"   Header:    {header_part}")
        print(f"   Payload:   {payload_part}")
        print(f"   Signature: {signature_part}")
        
        print(f"\n✅ Token格式验证通过!")
    
    print("\n" + "=" * 100)
    print("🎯 最终JWT Token")
    print("=" * 100)
    print(f"\n{jwt_token}")
    
    # 保存到文件
    with open("final_jwt_token.txt", "w") as f:
        f.write(jwt_token)
    
    print(f"\n✅ Token已保存到: final_jwt_token.txt")
    
except Exception as e:
    print(f"\n❌ JWT生成失败: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 100)
print("📋 Token信息汇总")
print("=" * 100)
print(f"📋 kid (凭据ID): CJ59BRBWA7")
print(f"📋 sub (主题): 35KX2ABAWN")
print(f"📋 算法: EdDSA")
print(f"📋 有效期: 10年")
print("=" * 100)
