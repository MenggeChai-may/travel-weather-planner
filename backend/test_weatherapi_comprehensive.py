#!/usr/bin/env python3
# 天气API全面测试脚本

import requests
import json
import time
from datetime import datetime

BASE_URL = "http://localhost:5000"
TEST_LOCATIONS = ["上海", "北京", "广州", "深圳", "杭州", "成都"]

print("=" * 100)
print("🧪 天气API全面测试")
print("=" * 100)
print(f"📅 测试时间: {datetime.now()}")
print(f"🌐 基础URL: {BASE_URL}")
print("=" * 100)

# 测试1: API状态检查
print("\n" + "=" * 100)
print("1️⃣  API状态检查")
print("=" * 100)

try:
    response = requests.get(f"{BASE_URL}/api/status", timeout=5)
    data = response.json()
    
    print(f"✅ 状态码: {response.status_code}")
    print(f"📊 状态数据: {json.dumps(data, indent=2, ensure_ascii=False)}")
    
except Exception as e:
    print(f"❌ 请求失败: {e}")

# 测试2: 正常请求 - 获取上海天气
print("\n" + "=" * 100)
print("2️⃣  正常请求 - 获取上海天气")
print("=" * 100)

try:
    response = requests.get(f"{BASE_URL}/api/weather/7d?location=上海", timeout=10)
    
    print(f"✅ 状态码: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"📊 响应: {json.dumps(data, indent=2, ensure_ascii=False)}")
        
        if data.get("code") == "200" and data.get("daily"):
            today = data["daily"][0]
            print(f"\n✅ 今天的天气:")
            print(f"   日期: {today['date']}")
            print(f"   温度: {today['tempMin']}°C / {today['tempMax']}°C")
            print(f"   天气代码: {today['iconDay']}")
            print(f"   降水概率: {today['pop']}%")
            print(f"   数据来源: {data.get('data_source', 'unknown')}")

except Exception as e:
    print(f"❌ 请求失败: {e}")
    import traceback
    traceback.print_exc()

# 测试3: 测试多个城市
print("\n" + "=" * 100)
print("3️⃣  多城市测试")
print("=" * 100)

for location in TEST_LOCATIONS:
    try:
        print(f"\n📍 测试城市: {location}")
        response = requests.get(f"{BASE_URL}/api/weather/7d?location={location}", timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            if data.get("code") == "200" and data.get("daily"):
                today = data["daily"][0]
                print(f"   ✅ 成功: {today['tempMin']}°C / {today['tempMax']}°C, 来源: {data.get('data_source', 'unknown')}")
            else:
                print(f"   ⚠️  响应异常")
        else:
            print(f"   ❌ HTTP错误: {response.status_code}")
            
    except Exception as e:
        print(f"   ❌ 请求失败: {e}")

# 测试4: 缺失参数 - 错误处理
print("\n" + "=" * 100)
print("4️⃣  缺失参数 - 错误处理")
print("=" * 100)

try:
    response = requests.get(f"{BASE_URL}/api/weather/7d", timeout=5)
    print(f"✅ 状态码: {response.status_code}")
    
    if response.status_code == 400:
        print(f"✅ 正确返回400错误")
        data = response.json()
        print(f"📊 错误信息: {data.get('message', '')}")
    else:
        print(f"⚠️  预期400，实际得到{response.status_code}")
        
except Exception as e:
    print(f"❌ 请求失败: {e}")

# 测试5: 测试未知城市
print("\n" + "=" * 100)
print("5️⃣  未知城市 - 默认数据")
print("=" * 100)

try:
    unknown_location = "未知城市123"
    print(f"📍 测试城市: {unknown_location}")
    
    response = requests.get(f"{BASE_URL}/api/weather/7d?location={unknown_location}", timeout=10)
    
    if response.status_code == 200:
        data = response.json()
        if data.get("code") == "200" and data.get("daily"):
            print(f"✅ 成功返回默认数据，来源: {data.get('data_source', 'unknown')}")
            today = data["daily"][0]
            print(f"   天气: {today['tempMin']}°C / {today['tempMax']}°C")
            
except Exception as e:
    print(f"❌ 请求失败: {e}")

# 测试6: 并发测试（简单版）
print("\n" + "=" * 100)
print("6️⃣  快速连续请求")
print("=" * 100)

start_time = time.time()
success_count = 0

for i in range(5):
    try:
        location = TEST_LOCATIONS[i % len(TEST_LOCATIONS)]
        response = requests.get(f"{BASE_URL}/api/weather/7d?location={location}", timeout=5)
        
        if response.status_code == 200 and response.json().get("code") == "200":
            success_count += 1
            print(f"✅ [{i+1}/5] {location} 成功")
        else:
            print(f"⚠️  [{i+1}/5] {location} 异常")
            
    except Exception as e:
        print(f"❌ [{i+1}/5] 失败: {e}")

end_time = time.time()
print(f"\n⏱️ 总耗时: {end_time - start_time:.2f}秒")
print(f"✅ 成功: {success_count}/5")

# 测试总结
print("\n" + "=" * 100)
print("📋 测试总结")
print("=" * 100)
print("✅ 已测试的场景:")
print("   1. API状态检查")
print("   2. 正常请求（上海）")
print("   3. 多城市测试")
print("   4. 缺失参数（错误处理）")
print("   5. 未知城市（默认数据）")
print("   6. 快速连续请求")
print("\n💡 如果需要启用真实API:")
print("   1. 注册 https://www.weatherapi.com/ 获取API Key")
print("   2. 在代码中配置 WEATHER_API_KEY")
print("   3. 设置 USE_REAL_API = True")
print("=" * 100)
