#!/usr/bin/env python3
# 用ed25519-private.pem！

import requests
import jwt
import time
import hashlib
from cryptography.hazmat.primitives import serialization

print("=" * 120)
print("🎯 用ed25519-private.pem！")
print("=" * 120)

# 使用ed25519-private.pem！
with open("ed25519-private.pem", "r") as f:
    PRIVATE_KEY = f.read()

print(f"\n私钥内容:")
print(PRIVATE_KEY)

KID = "C75DVWNUD6"
SUB = "35KX2ABAWN"
API_HOST = "je359gfj22.re.qweatherapi.com"
LOCATION_ID = "101020100"

# 验证这个私钥对应的公钥SHA256
private_key = serialization.load_pem_private_key(PRIVATE_KEY.encode('utf-8'), password=None)
public_key = private_key.public_key()
public_key_pem = public_key.public_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PublicFormat.SubjectPublicKeyInfo
)
sha256 = hashlib.sha256(public_key_pem).hexdigest()
target_sha = "fa9e726483bf99e6104c0165bdc2c00f5c1bf1bd7bc53d7fc17367511db75d9f"

print(f"\n私钥对应的公钥SHA256: {sha256}")
print(f"目标SHA256: {target_sha}")

print(f"\n{'='*120}")
if sha256 == target_sha:
    print("✅✅✅ 完美配对！！！")
else:
    print("❌ 不配对！")

if sha256 == target_sha:
    # 生成JWT
    print(f"\n{'='*120}")
    print("🚀 生成JWT并测试！")
    print(f"{'='*120}")
    
    header = {"alg": "EdDSA", "kid": KID}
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
    
    print(f"\nJWT Token: {jwt_token}")
    
    # 调用API
    url = f"https://{API_HOST}/v7/weather/7d"
    headers = {
        "Authorization": f"Bearer {jwt_token}",
        "Accept": "application/json"
    }
    params = {"location": LOCATION_ID}
    
    print(f"\n📡 调用API...")
    
    try:
        response = requests.get(url, params=params, headers=headers, timeout=15)
        
        print(f"\n✅ 状态码: {response.status_code}")
        print(f"\n响应: {response.text}")
        
        if response.status_code == 200:
            data = response.json()
            if data.get("code") == "200":
                print(f"\n🎉🎉🎉 成功！！！")
                print(f"\n天气数据:")
                for day in data.get("daily", []):
                    print(f"  {day['fxDate']}: {day['textDay']}, {day['tempMin']} ~ {day['tempMax']}")
                
                # 更新后端
                update_backend(KID, PRIVATE_KEY)
            else:
                print(f"\n⚠️ API错误: {data.get('code')}")
                
    except Exception as e:
        print(f"\n❌ 异常: {e}")
        import traceback
        traceback.print_exc()
else:
    print(f"\n❌ 不配对，需要正确私钥！")

def update_backend(kid, pk):
    """更新后端"""
    print(f"\n📝 更新后端...")
    
    with open("app.py", "r") as f:
        content = f.read()
    
    content = content.replace("'kid': 'CJ59BRBWA7'", f"'kid': '{kid}'")
    content = content.replace("'enabled': False", "'enabled': True")
    
    # 更新私钥
    old_pk = """-----BEGIN PRIVATE KEY-----
MC4CAQAwBQYDK2VwBCIEIFRHx8diaBHnNfpzAuc/c2EAhOTYdQkuP+k/eQYcXHik
-----END PRIVATE KEY-----"""
    content = content.replace(old_pk, pk)
    
    with open("app.py", "w") as f:
        f.write(content)
    
    print(f"✅ 后端已更新！")

print(f"\n{'='*120}")
