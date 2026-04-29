#!/usr/bin/env python3
# 验证和风天气API是否能正常调用

import requests
import jwt
import time

# 和风天气配置
HEFENG_CONFIG = {
    "api_host": "je359gfj22.re.qweatherapi.com",
    "private_key": """-----BEGIN PRIVATE KEY-----
MC4CAQAwBQYDK2VwBCIEIFRHx8diaBHnNfpzAuc/c2EAhOTYdQkuP+k/eQYcXHik
-----END PRIVATE KEY-----""",
    "kid": "CJ59BRBWA7",
    "sub": "35KX2ABAWN"
}

# 城市LocationID映射
CITY_LOCATION_ID = {
    "北京": "101010100",
    "上海": "101020100",
    "广州": "101280101",
    "深圳": "101280601",
    "杭州": "101210101",
    "成都": "101270101"
}

def generate_hefeng_jwt():
    """生成和风天气JWT"""
    header = {"alg": "EdDSA", "kid": HEFENG_CONFIG["kid"]}
    current_time = int(time.time())
    payload = {
        "sub": HEFENG_CONFIG["sub"],
        "iat": current_time - 30,
        "exp": current_time + 315360000
    }
    return jwt.encode(payload, HEFENG_CONFIG["private_key"], algorithm="EdDSA", headers=header)

def test_hefeng_api(location, location_id):
    """测试和风天气API"""
    print(f"\n{'=' * 80}")
    print(f"📊 测试城市: {location} (LocationID: {location_id})")
    print(f"{'=' * 80}")
    
    try:
        jwt_token = generate_hefeng_jwt()
        url = f"https://{HEFENG_CONFIG['api_host']}/v7/weather/7d"
        headers = {"Authorization": f"Bearer {jwt_token}", "Accept": "application/json"}
        params = {"location": location_id}
        
        print(f"📡 请求URL: {url}")
        print(f"🔑 JWT Token: {jwt_token[:50]}...")
        
        response = requests.get(url, params=params, headers=headers, timeout=15)
        
        print(f"✅ 状态码: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"📄 API响应: {data}")
            
            if data.get("code") == "200":
                print("🎉 和风天气API调用成功！")
                return True, data
            else:
                print(f"❌ API返回错误码: {data.get('code')}")
                return False, data
        else:
            print(f"❌ 请求失败: {response.text}")
            return False, None
        
    except Exception as e:
        print(f"❌ 异常: {e}")
        import traceback
        traceback.print_exc()
        return False, None

# 主程序
print("=" * 80)
print("🌤️ 和风天气API验证")
print("=" * 80)

# 测试上海天气
location = "上海"
location_id = CITY_LOCATION_ID[location]

success, data = test_hefeng_api(location, location_id)

if success:
    print("\n🎉 验证成功！")
    print("\n💡 现在可以启用真实API了")
else:
    print("\n⚠️ 验证失败，请检查配置")
