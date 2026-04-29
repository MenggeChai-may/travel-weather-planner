#!/usr/bin/env python3
# 使用生成的JWT Token调用和风天气API

import requests
import json

print("=" * 100)
print("🚀 测试和风天气API (使用JWT Token)")
print("=" * 100)

# JWT Token
JWT_TOKEN = "eyJhbGciOiJFZERTQSIsImtpZCI6IkNKNTlCUkJXQTciLCJ0eXAiOiJKV1QifQ.eyJzdWIiOiIzNUtYMkFCQVdOIiwiaWF0IjoxNzc3MzYzODYzLCJleHAiOjIwOTI3MjM4OTN9.7c_gY20rDzhmuLLUsWzdJ3sGDyobvUqGyQJGUnFqEhT_D_lQzqlSWA32PByJiAiMN_FXUEeTtVqJgEhVFj2DCQ"

# API配置
LOCATION_ID = "101020100"  # 上海
DAYS = "7d"

print(f"\n📋 测试信息:")
print(f"   位置: 上海 ({LOCATION_ID})")
print(f"   天数: {DAYS}")

# 构建请求
url = f"https://api.qweather.com/v7/weather/{DAYS}"
headers = {
    "Authorization": f"Bearer {JWT_TOKEN}",
    "Accept": "application/json"
}
params = {
    "location": LOCATION_ID
}

print(f"\n📡 请求信息:")
print(f"   URL: {url}")
print(f"   Headers: {headers}")
print(f"   Params: {params}")

print(f"\n" + "=" * 100)
print("⏳ 正在发送请求...")
print("=" * 100)

try:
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
    else:
        print(f"\n❌ HTTP错误: {response.status_code}")
        
except requests.exceptions.Timeout:
    print(f"\n❌ 请求超时")
except requests.exceptions.ConnectionError:
    print(f"\n❌ 网络连接错误")
except Exception as e:
    print(f"\n❌ 请求失败: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 100)
print("📋 提示")
print("=" * 100)
print("如果仍然出现403错误，请确认:")
print("1. 公钥是否已正确上传到和风天气控制台")
print("2. kid (CJ59BRBWA7) 是否与控制台中的凭据ID匹配")
print("3. API Key/项目是否有调用权限")
print("4. 是否有IP白名单限制")
print("=" * 100)
