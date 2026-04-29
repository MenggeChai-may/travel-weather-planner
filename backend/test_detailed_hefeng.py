#!/usr/bin/env python3
# 和风天气API详细配置验证
# 严格按照用户指定参数：35KX2ABAWN (sub) 及 je359gfj22.re.qweatherapi.com

import requests
import jwt
import time

HEFENG_CONFIG = {
    "api_host": "je359gfj22.re.qweatherapi.com",
    "private_key": """-----BEGIN PRIVATE KEY-----
MC4CAQAwBQYDK2VwBCIEIFRHx8diaBHnNfpzAuc/c2EAhOTYdQkuP+k/eQYcXHik
-----END PRIVATE KEY-----""",
    "kid": "CJ59BRBWA7",  # Credential ID 来自和风天气控制台
    "sub": "35KX2ABAWN"    # 用户确认的 sub
}

CITY_LOCATION_ID = {
    "北京": "101010100",
    "上海": "101020100",
    "广州": "101280101",
    "深圳": "101280601",
    "杭州": "101210101",
    "成都": "101270101"
}

def generate_hefeng_jwt():
    """生成和风天气JWT，严格按照规范"""
    header = {
        "alg": "EdDSA",
        "kid": HEFENG_CONFIG["kid"]
    }
    
    current_time = int(time.time())
    payload = {
        "sub": HEFENG_CONFIG["sub"],  # 35KX2ABAWN
        "iat": current_time - 30,       # 当前时间减30秒容错
        "exp": current_time + 315360000    # 10年过期
    }
    
    jwt_token = jwt.encode(
        payload,
        HEFENG_CONFIG["private_key"],
        algorithm="EdDSA",
        headers=header
    )
    
    return jwt_token

def test_api(location, location_id):
    """严格测试和风天气API"""
    print(f"\n{'='*80}")
    print(f"🌤️ 和风天气API详细测试")
    print(f"{'='*80}")
    print(f"📍 测试城市: {location}")
    print(f"📍 LocationID: {location_id}")
    print(f"🎯 API Host: {HEFENG_CONFIG['api_host']}")
    print(f"🎯 KID (Credential ID): {HEFENG_CONFIG['kid']}")
    print(f"🎯 SUB (Project ID): {HEFENG_CONFIG['sub']}")
    print(f"{'='*80}")
    
    try:
        jwt_token = generate_hefeng_jwt()
        url = f"https://{HEFENG_CONFIG['api_host']}/v7/weather/7d"
        
        headers = {
            "Authorization": f"Bearer {jwt_token}",
            "Accept": "application/json"
        }
        
        params = {
            "location": location_id
        }
        
        print(f"\n📡 发送请求...")
        print(f"   URL: {url}")
        print(f"   请求头: {headers}")
        
        response = requests.get(url, params=params, headers=headers, timeout=15)
        
        print(f"\n✅ 响应状态码: {response.status_code}")
        print(f"📄 响应头: {dict(response.headers)}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"\n📊 API响应数据:")
            print(json.dumps(data, ensure_ascii=False, indent=4))
            
            if data.get("code") == "200":
                print(f"\n🎉 和风天气API调用成功！")
                return True
            else:
                print(f"\n❌ API返回错误码: {data.get('code')}")
                return False
        else:
            print(f"\n❌ 请求失败: {response.text}")
            return False
            
    except Exception as e:
        print(f"\n❌ 异常: {e}")
        import traceback
        print(f"\n📋 堆栈跟踪:")
        traceback.print_exc()
        return False

if __name__ == "__main__":
    import json
    
    location = "上海"
    location_id = CITY_LOCATION_ID[location]
    
    success = test_api(location, location_id)
    
    print(f"\n{'='*80}")
    if success:
        print("✅ 测试通过！")
    else:
        print("❌ 测试失败")
    print(f"{'='*80}")
