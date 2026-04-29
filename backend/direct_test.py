#!/usr/bin/env python3
# 详细的和风天气API调试

import requests
import json
import jwt
import time

# 和风天气配置 (直接在此测试，不通过Flask)
HEFENG_CONFIG = {
    "api_host": "je359gfj22.re.qweatherapi.com",
    "private_key": """-----BEGIN PRIVATE KEY-----
MC4CAQAwBQYDK2VwBCIEIFRHx8diaBHnNfpzAuc/c2EAhOTYdQkuP+k/eQYcXHik
-----END PRIVATE KEY-----""",
    "kid": "CJ59BRBWA7",
    "sub": "35KX2ABAWN"
}

CITY_LOCATION_ID = {
    "北京": "101010100",
    "上海": "101020100"
}

def generate_jwt():
    header = {"alg": "EdDSA", "kid": HEFENG_CONFIG["kid"]}
    current_time = int(time.time())
    payload = {
        "sub": HEFENG_CONFIG["sub"],
        "iat": current_time - 30,
        "exp": current_time + 315360000
    }
    return jwt.encode(payload, HEFENG_CONFIG["private_key"], algorithm="EdDSA", headers=header)

def test_api_direct():
    print("="*100)
    print("🌤️ 直接测试和风天气API")
    print("="*100)
    
    jwt_token = generate_jwt()
    location = "上海"
    location_id = CITY_LOCATION_ID[location]
    
    url = f"https://{HEFENG_CONFIG['api_host']}/v7/weather/7d"
    headers = {
        "Authorization": f"Bearer {jwt_token}",
        "Accept": "application/json"
    }
    params = {"location": location_id}
    
    print(f"\n📡 请求信息:")
    print(f"   URL: {url}")
    print(f"   Authorization: Bearer {jwt_token[:50]}...")
    print(f"   Params: {params}")
    
    print(f"\n⏱️  发送请求...")
    try:
        response = requests.get(url, params=params, headers=headers, timeout=20)
        
        print(f"\n✅ 响应状态码: {response.status_code}")
        print(f"\n📄 响应头:")
        for k, v in response.headers.items():
            print(f"   {k}: {v}")
        
        print(f"\n📊 响应内容:")
        try:
            data = response.json()
            print(json.dumps(data, ensure_ascii=False, indent=4))
        except Exception as e:
            print(f"   (非JSON) {response.text}")
            
    except Exception as e:
        print(f"\n❌ 异常: {e}")
        import traceback
        print(f"\n📋 堆栈:")
        traceback.print_exc()

if __name__ == "__main__":
    test_api_direct()
