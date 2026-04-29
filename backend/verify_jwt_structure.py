#!/usr/bin/env python3
# 完整的JWT生成和解析验证

import jwt
import time
import base64
import json

HEFENG_CONFIG = {
    "private_key": """-----BEGIN PRIVATE KEY-----
MC4CAQAwBQYDK2VwBCIEIFRHx8diaBHnNfpzAuc/c2EAhOTYdQkuP+k/eQYcXHik
-----END PRIVATE KEY-----""",
    "kid": "CJ59BRBWA7",
    "sub": "35KX2ABAWN"
}

def generate_and_parse_jwt():
    print("=" * 120)
    print("🌤️ JWT生成与解析验证")
    print("=" * 120)
    
    # 1. 生成JWT
    header = {
        "alg": "EdDSA",
        "kid": HEFENG_CONFIG["kid"]
    }
    
    current_time = int(time.time())
    payload = {
        "sub": HEFENG_CONFIG["sub"],
        "iat": current_time - 30,
        "exp": current_time + 315360000
    }
    
    print(f"\n📋 Header:")
    print(json.dumps(header, ensure_ascii=False, indent=4))
    
    print(f"\n📋 Payload:")
    print(json.dumps(payload, ensure_ascii=False, indent=4))
    
    # 生成JWT
    jwt_token = jwt.encode(
        payload,
        HEFENG_CONFIG["private_key"],
        algorithm="EdDSA",
        headers=header
    )
    
    print(f"\n🔑 生成的JWT Token:")
    print(jwt_token)
    
    # 2. 解析JWT (验证结构)
    print(f"\n{'='*120}")
    print("📊 JWT结构分解")
    print(f"{'='*120}")
    
    parts = jwt_token.split('.')
    print(f"\nJWT有 {len(parts)} 个部分")
    
    # 解析各部分
    for i, part in enumerate(parts):
        print(f"\n📌 Part {i+1}:")
        # 补全Base64
        padded_part = part + '=' * ((4 - len(part) % 4) % 4)
        try:
            decoded = base64.urlsafe_b64decode(padded_part)
            try:
                # 尝试解析为JSON
                json_data = json.loads(decoded.decode('utf-8'))
                print(json.dumps(json_data, ensure_ascii=False, indent=4))
            except:
                # 不是JSON，打印原始内容
                print(decoded)
        except Exception as e:
            print(f"  解码失败: {e}")
            print(f"  原始值: {part}")
    
    return jwt_token

if __name__ == "__main__":
    token = generate_and_parse_jwt()
    
    print(f"\n{'='*120}")
    print("📡 您可以用这个Token测试一下是否是您之前提供的格式")
    print(f"{'='*120}")
