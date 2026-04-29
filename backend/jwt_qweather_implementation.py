#!/usr/bin/env python3
# 和风天气ED25519 JWT完整实现

import requests
import json
import time
import base64
import jwt

print("=" * 100)
print("🔐 和风天气ED25519 JWT认证实现")
print("=" * 100)

# 加载密钥
PRIVATE_KEY_PATH = "ed25519-private.pem"
PUBLIC_KEY_PATH = "ed25519-public.pem"
HEFENG_API_KEY = "3b23528096d347b9ade4a0db934c8d24"

print(f"\n📋 加载密钥文件:")
print(f"   私钥: {PRIVATE_KEY_PATH}")
print(f"   公钥: {PUBLIC_KEY_PATH}")

try:
    with open(PRIVATE_KEY_PATH, "r") as f:
        private_key_pem = f.read()
    with open(PUBLIC_KEY_PATH, "r") as f:
        public_key_pem = f.read()
    
    print(f"\n✅ 密钥加载成功")
    print(f"\n📋 公钥内容 (请上传到和风天气控制台):")
    print(public_key_pem)
    
except FileNotFoundError as e:
    print(f"\n❌ 密钥文件不存在: {e}")
    exit(1)

# JWT生成函数
def generate_qweather_jwt(private_key_pem, api_key):
    """生成和风天气JWT Token"""
    
    # JWT Payload
    now = int(time.time())
    payload = {
        "iss": "qweather",
        "sub": api_key,
        "iat": now,
        "exp": now + 3600  # 1小时过期
    }
    
    # 使用ED25519签名
    try:
        token = jwt.encode(
            payload,
            private_key_pem,
            algorithm="EdDSA"
        )
        
        print(f"\n✅ JWT生成成功")
        print(f"\n📋 JWT Token:")
        print(token)
        
        return token
        
    except Exception as e:
        print(f"\n❌ JWT生成失败: {e}")
        import traceback
        traceback.print_exc()
        return None

# API调用函数
def call_qweather_api(jwt_token, location_id="101020100", days="7d"):
    """调用和风天气API"""
    
    print(f"\n" + "=" * 100)
    print("🚀 调用和风天气API")
    print("=" * 100)
    
    url = f"https://api.qweather.com/v7/weather/{days}"
    headers = {
        "Authorization": f"Bearer {jwt_token}",
        "Accept": "application/json"
    }
    params = {
        "location": location_id
    }
    
    print(f"\n📡 请求信息:")
    print(f"   URL: {url}")
    print(f"   位置: {location_id}")
    print(f"   Headers: {headers}")
    print(f"   Params: {params}")
    
    try:
        print(f"\n⏳ 正在发送请求...")
        response = requests.get(url, params=params, headers=headers, timeout=15)
        
        print(f"\n✅ 响应状态码: {response.status_code}")
        print(f"\n📋 响应头: {dict(response.headers)}")
        
        print(f"\n📄 响应内容:")
        print(response.text)
        
        if response.status_code == 200:
            try:
                data = response.json()
                print(f"\n🔍 格式化JSON:")
                print(json.dumps(data, indent=4, ensure_ascii=False))
                
                if data.get("code") == "200":
                    print(f"\n🎉 API调用成功！")
                    print(f"\n📊 天气数据:")
                    for day in data.get("daily", []):
                        print(f"   {day['fxDate']}: {day['textDay']}, {day['tempMin']}°C ~ {day['tempMax']}°C")
                else:
                    print(f"\n⚠️ API返回错误码: {data.get('code')}")
                    
            except Exception as e:
                print(f"\n❌ JSON解析失败: {e}")
                import traceback
                traceback.print_exc()
        
        return response
        
    except requests.exceptions.Timeout:
        print(f"\n❌ 请求超时")
    except requests.exceptions.ConnectionError:
        print(f"\n❌ 网络连接错误")
    except Exception as e:
        print(f"\n❌ 请求失败: {e}")
        import traceback
        traceback.print_exc()
    
    return None

print("\n" + "=" * 100)
print("🔑 生成JWT Token")
print("=" * 100)

jwt_token = generate_qweather_jwt(private_key_pem, HEFENG_API_KEY)

if jwt_token:
    print("\n" + "=" * 100)
    print("🎯 下一步操作")
    print("=" * 100)
    print("\n📋 请执行以下步骤:")
    print("\n1️⃣  登录 https://dev.qweather.com/")
    print("2️⃣  进入您的项目设置")
    print("3️⃣  找到密钥管理或JWT配置")
    print("4️⃣  将上面的公钥内容粘贴并上传")
    print("5️⃣  等待公钥验证通过")
    print("6️⃣  确认无误后，告诉我可以继续了")
    print("\n💡 提示: 上传公钥后，我们将测试API调用")
    print("=" * 100)
    
    # 保存JWT Token供后续使用
    with open("jwt_token.txt", "w") as f:
        f.write(jwt_token)
    print(f"\n✅ JWT Token已保存到: jwt_token.txt")
else:
    print("\n❌ 无法生成JWT Token")
