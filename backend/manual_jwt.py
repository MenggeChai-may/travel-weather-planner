#!/usr/bin/env python3
# 手动生成JWT，完全控制header（不加typ）

import hashlib
import base64
import json
import time
import requests
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ed25519

print("=" * 120)
print("🔧 完全手动生成JWT，不使用PyJWT库")
print("=" * 120)

# 私钥
PRIVATE_KEY = """-----BEGIN PRIVATE KEY-----
MC4CAQAwBQYDK2VwBCIEIFRHx8diaBHnNfpzAuc/c2EAhOTYdQkuP+k/eQYcXHik
-----END PRIVATE KEY-----"""

# 加载私钥
private_key = serialization.load_pem_private_key(PRIVATE_KEY.encode('utf-8'), password=None)

# 配置
KID = "C75DVWNUD6"
SUB = "35KX2ABAWN"
API_HOST = "je359gfj22.re.qweatherapi.com"
LOCATION_ID = "101020100"

# 1. 构建header（注意：不加typ字段！）
header = {
    "alg": "EdDSA",
    "kid": KID
}
print(f"\n1️⃣  Header:")
print(json.dumps(header, indent=4))

# 2. 构建payload
current_time = int(time.time())
payload = {
    "sub": SUB,
    "iat": current_time - 30,
    "exp": current_time + 315360000
}
print(f"\n2️⃣  Payload:")
print(json.dumps(payload, indent=4))

# 3. Base64URL编码函数（不填充）
def base64url_encode(data):
    if isinstance(data, dict):
        data = json.dumps(data, separators=(',', ':')).encode('utf-8')
    encoded = base64.urlsafe_b64encode(data).decode('utf-8')
    return encoded.rstrip('=')

header_b64 = base64url_encode(header)
payload_b64 = base64url_encode(payload)

print(f"\n3️⃣  Header Base64URL:")
print(header_b64)

print(f"\n4️⃣  Payload Base64URL:")
print(payload_b64)

# 5. 构建待签名消息
message = f"{header_b64}.{payload_b64}".encode('utf-8')
print(f"\n5️⃣  待签名消息 (长度: {len(message)}):")
print(message)

# 6. 使用Ed25519签名
signature = private_key.sign(message)
print(f"\n6️⃣  签名 (原始字节):")
print(repr(signature))

# 7. Base64URL编码签名
signature_b64 = base64url_encode(signature)
print(f"\n7️⃣  Signature Base64URL:")
print(signature_b64)

# 8. 构建完整JWT
jwt_token = f"{header_b64}.{payload_b64}.{signature_b64}"
print(f"\n8️⃣  完整JWT Token:")
print(jwt_token)

# 9. 测试API
print(f"\n{'='*120}")
print("🚀 测试和风天气API")
print(f"{'='*120}")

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
        data = response.json()
        if data.get("code") == "200":
            print(f"\n🎉🎉🎉 和风天气API调用成功！！！")
            print(f"\n📊 天气数据:")
            for day in data.get("daily", []):
                print(f"   {day['fxDate']}: {day['textDay']}, {day['tempMin']}°C ~ {day['tempMax']}°C")
            
            print(f"\n🚀 更新后端代码！")
            update_backend(jwt_token, KID)
            
        else:
            print(f"\n⚠️ API返回错误码: {data.get('code')}")
            
except Exception as e:
    print(f"\n❌ 异常: {e}")
    import traceback
    traceback.print_exc()

def update_backend(token, kid):
    """更新后端代码"""
    print(f"\n📝 更新后端...")
    
    with open("app.py", "r") as f:
        content = f.read()
    
    # 替换配置
    content = content.replace("'kid': 'CJ59BRBWA7'", f"'kid': '{kid}'")
    content = content.replace("'enabled': False", "'enabled': True")
    
    with open("app.py", "w") as f:
        f.write(content)
    
    print(f"✅ 后端已更新！")

print(f"\n{'='*120}")
