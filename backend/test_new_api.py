#!/usr/bin/env python3
# 使用新的API地址和JWT Token测试和风天气

import requests
import json

print("=" * 100)
print("🚀 测试和风天气API (新地址)")
print("=" * 100)

# 配置
JWT_TOKEN = "eyJhbGciOiJFZERTQSIsImtpZCI6IkNKNTlCUkJXQTciLCJ0eXAiOiJKV1QifQ.eyJzdWIiOiIzNUtYMkFCQVdOIiwiaWF0IjoxNzc3MzYzODYzLCJleHAiOjIwOTI3MjM4OTN9.7c_gY20rDzhmuLLUsWzdJ3sGDyobvUqGyQJGUnFqEhT_D_lQzqlSWA32PByJiAiMN_FXUEeTtVqJgEhVFj2DCQ"

# 新的API地址
API_HOST = "je359gfj22.re.qweatherapi.com"
LOCATION_ID = "101020100"  # 上海
DAYS = "7d"

print(f"\n📋 配置信息:")
print(f"   API地址: {API_HOST}")
print(f"   位置: 上海 ({LOCATION_ID})")
print(f"   天数: {DAYS}")

# 构建请求
url = f"https://{API_HOST}/v7/weather/{DAYS}"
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

# 显示curl命令
print(f"\n" + "=" * 100)
print("📋 等效的curl命令:")
print("=" * 100)
curl_cmd = f'''curl -X GET --compressed \\
  -H "Authorization: Bearer {JWT_TOKEN}" \\
  "https://{API_HOST}/v7/weather/{DAYS}?location={LOCATION_ID}"'''
print(curl_cmd)

print(f"\n" + "=" * 100)
print("⏳ 正在发送请求...")
print("=" * 100)

try:
    # 使用requests发送请求，支持压缩
    response = requests.get(
        url,
        params=params,
        headers=headers,
        timeout=15
    )
    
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
print("📋 测试总结")
print("=" * 100)
print("如果仍然失败，请检查:")
print("1. 公钥是否已正确上传到和风天气控制台")
print("2. kid (CJ59BRBWA7) 是否匹配")
print("3. 新的API地址是否正确")
print("4. 网络连接是否正常")
print("=" * 100)
