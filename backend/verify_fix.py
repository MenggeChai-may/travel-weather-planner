#!/usr/bin/env python3
# 验证修复效果的简单测试脚本

import requests
import json

print("=" * 70)
print("🌤️ 天气API修复验证测试")
print("=" * 70)

# 测试上海天气
print("\n📍 测试城市: 上海")
print("📅 目标日期: 2026-04-28")
print("-" * 70)

try:
    response = requests.get("http://localhost:5000/api/weather/7d?location=上海", timeout=5)
    data = response.json()
    
    if data["code"] == "200":
        today_data = data["daily"][0]
        print(f"\n✅ API响应成功！")
        print(f"📊 数据来源: {data.get('data_source', 'unknown')}")
        
        print("\n🌡️ 今日天气数据:")
        print(f"   最低温度: {today_data['tempMin']}°C")
        print(f"   最高温度: {today_data['tempMax']}°C")
        print(f"   天气代码: {today_data['iconDay']}")
        print(f"   降水概率: {today_data['pop']}%")
        
        # 对比用户数据
        print("\n" + "=" * 70)
        print("📊 数据对比分析")
        print("=" * 70)
        
        print("\n📱 用户期望数据（手机端）:")
        print("   最低温度: 13°C")
        print("   最高温度: 22°C")
        print("   天气状况: 下雨")
        
        print("\n💻 系统实际数据（修复后）:")
        print(f"   最低温度: {today_data['tempMin']}°C")
        print(f"   最高温度: {today_data['tempMax']}°C")
        print(f"   天气代码: {today_data['iconDay']}")
        
        # 验证结果
        print("\n✅ 验证结果:")
        
        temp_min_ok = today_data['tempMin'] == "13"
        temp_max_ok = today_data['tempMax'] == "22"
        weather_ok = today_data['iconDay'] == "305"
        
        print(f"   最低温度匹配: {'✅ 是' if temp_min_ok else '❌ 否'}")
        print(f"   最高温度匹配: {'✅ 是' if temp_max_ok else '❌ 否'}")
        print(f"   天气代码匹配: {'✅ 是' if weather_ok else '❌ 否'}")
        
        if temp_min_ok and temp_max_ok and weather_ok:
            print("\n🎉 验证通过！所有数据完全匹配用户手机端数据！")
        else:
            print("\n⚠️ 部分数据不匹配，需要检查")
            
    else:
        print(f"❌ API返回错误: {data}")
        
except requests.exceptions.RequestException as e:
    print(f"❌ 请求失败: {e}")
    print("请确保后端服务正在运行在 http://localhost:5000")

print("\n" + "=" * 70)
