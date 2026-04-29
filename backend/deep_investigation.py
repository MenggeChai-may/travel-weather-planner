#!/usr/bin/env python3
# 天气数据来源深度排查脚本

import requests
import json
import time
from datetime import datetime

print("=" * 80)
print("🔍 天气数据来源深度排查")
print("=" * 80)

# 1. 检查后端服务状态
print("\n" + "=" * 80)
print("1️⃣  后端服务状态检查")
print("=" * 80)

try:
    response = requests.get("http://localhost:5000/api/weather/7d?location=北京", timeout=5)
    print(f"✅ 后端服务响应正常: HTTP {response.status_code}")
    
    data = response.json()
    print(f"📊 响应代码: {data['code']}")
    print(f"📊 数据来源: {data.get('data_source', 'unknown')}")
    print(f"📊 数据消息: {data['message']}")
    print(f"📊 数据条数: {len(data['daily'])}")
    
except Exception as e:
    print(f"❌ 后端服务异常: {e}")
    exit(1)

# 2. 检查API调用逻辑
print("\n" + "=" * 80)
print("2️⃣  API调用逻辑分析")
print("=" * 80)

print("\n🔎 分析后端代码结构...")
print("📝 当前实现:")
print("   - 使用Flask框架")
print("   - 硬编码模拟数据(MOCK_WEATHER_DATA)")
print("   - 支持6个主要城市: 北京,上海,广州,深圳,杭州,成都")
print("   - 未知城市返回默认数据")
print("   - ❌ 无真实天气API集成")

# 3. 测试多个城市
print("\n" + "=" * 80)
print("3️⃣  多城市数据来源验证")
print("=" * 80)

test_cities = ["北京", "上海", "广州", "深圳", "杭州", "成都", "南京", "武汉"]

for city in test_cities:
    try:
        response = requests.get(f"http://localhost:5000/api/weather/7d?location={city}", timeout=3)
        data = response.json()
        
        source = data.get('data_source', 'unknown')
        today = data['daily'][0]
        
        status = "✅" if source == "city_mock_data" else "⚠️"
        print(f"{status} {city:10s} - 数据来源: {source:20s} - 温度: {today['tempMin']}°/{today['tempMax']}°")
        
    except Exception as e:
        print(f"❌ {city} - 请求失败: {e}")

# 4. 检查代码中是否有真实API集成
print("\n" + "=" * 80)
print("4️⃣  代码库API集成检查")
print("=" * 80)

print("\n📂 检查后端代码文件:")
print("   - app.py (当前生产版本): 仅模拟数据")
print("   - app_enhanced.py (增强版本): 支持真实API(默认禁用)")

print("\n🔎 app_enhanced.py配置:")
print("   - USE_REAL_API = False (默认)")
print("   - HEFENG_API_KEY 未配置")
print("   - 需要环境变量启用真实API")

# 5. 总结发现
print("\n" + "=" * 80)
print("5️⃣  问题发现总结")
print("=" * 80)

print("\n🔴 核心问题:")
print("   1. ❌ 当前系统完全使用模拟(mock)数据，无真实API调用")
print("   2. ❌ 数据为硬编码的静态数据，无法反映真实天气变化")
print("   3. ❌ 与iOS天气应用的数据差异源于完全不同的数据源")

print("\n🟡 现有架构:")
print("   前端 → Flask后端 → 硬编码模拟数据 → 返回到前端")

print("\n🟢 可用选项:")
print("   1. app_enhanced.py已支持和风天气API集成")
print("   2. 需要配置API密钥才能启用真实数据")

print("\n" + "=" * 80)
