#!/usr/bin/env python3
# 现在SHA-256匹配了，立即测试API！

import requests
import jwt
import time

print("=" * 120)
print("🎉 SHA-256匹配！现在测试真实API！")
print("=" * 120)

PRIVATE_KEY = """-----BEGIN PRIVATE KEY-----
MC4CAQAwBQYDK2VwBCIEIFRHx8diaBHnNfpzAuc/c2EAhOTYdQkuP+k/eQYcXHik
-----END PRIVATE KEY-----"""

KID = "C75DVWNUD6"
SUB = "35KX2ABAWN"
API_HOST = "je359gfj22.re.qweatherapi.com"
LOCATION_ID = "101020100"

# 生成JWT
header = {
    "alg": "EdDSA",
    "kid": KID
}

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

print(f"\n🎯 JWT Token:")
print(jwt_token)

# 测试API
print(f"\n{'='*120}")
print("🚀 发送请求到和风天气API")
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
            
            print(f"\n🚀 现在更新后端代码！")
            update_backend(KID)
            
        else:
            print(f"\n⚠️ API返回错误码: {data.get('code')}")
            
except Exception as e:
    print(f"\n❌ 异常: {e}")
    import traceback
    traceback.print_exc()

def update_backend(kid):
    """更新后端代码配置"""
    print(f"\n📝 更新后端代码 app.py...")
    
    # 读取当前app.py
    with open("app.py", "r") as f:
        content = f.read()
    
    # 更新配置
    content = content.replace("'kid': 'CJ59BRBWA7'", f"'kid': '{kid}'")
    
    with open("app.py", "w") as f:
        f.write(content)
    
    print(f"✅ 后端代码已更新！")
    print(f"   - HEFENG_CONFIG['kid'] 已更新为: {kid}")
    
    # 启用真实API
    if "'enabled': False" in content:
        content = content.replace("'enabled': False", "'enabled': True")
        with open("app.py", "w") as f:
            f.write(content)
        print(f"   - HEFENG_CONFIG['enabled'] 已更新为: True")
    
    print(f"\n{'='*120}")
    print("🎯 现在后端将使用真实天气API！")
    print(f"{'='*120}")

print(f"\n{'='*120}")
