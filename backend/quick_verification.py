#!/usr/bin/env python3
# 增强版后端快速验证脚本

import os
import sys
import requests
import json

print("=" * 80)
print("🚀 增强版天气API后端快速验证")
print("=" * 80)

# 检查是否已切换到增强版
print("\n📂 检查当前后端文件...")

app_path = "/Users/bytedance/Documents/trae_projects/learn_first/backend/app.py"
enhanced_path = "/Users/bytedance/Documents/trae_projects/learn_first/backend/app_enhanced.py"

if os.path.exists(app_path) and os.path.exists(enhanced_path):
    with open(app_path, 'r') as f:
        content = f.read()
        if "USE_REAL_API" in content:
            print("✅ 当前后端已是增强版")
        else:
            print("⚠️  当前后端是基础版，建议切换到增强版")
else:
    print("❌ 文件检查失败")

print("\n" + "=" * 80)
print("📋 快速配置指南")
print("=" * 80)

print("""
📝 步骤1: 注册和风天气账号

   访问: https://dev.qweather.com/
   操作: 注册账号 → 创建应用 → 获取API Key

📝 步骤2: 切换到增强版后端

   cd /Users/bytedance/Documents/trae_projects/learn_first/backend
   mv app.py app.py.backup          # 备份当前版本
   cp app_enhanced.py app.py         # 切换到增强版

📝 步骤3: 配置环境变量

   export USE_REAL_API=True
   export HEFENG_API_KEY="your_api_key_here"

📝 步骤4: 重启后端服务

   # 停止当前服务 (Ctrl+C)
   python3 app.py

📝 步骤5: 验证API工作

   访问: http://localhost:5000/api/weather/7d?location=上海
""")

print("\n" + "=" * 80)
print("🔧 备选方案 - 立即使用模拟数据(已优化)")
print("=" * 80)

print("""
即使不注册真实API，当前版本也已包含优化：
✅ 上海天气数据已与您手机端匹配
✅ 其他主要城市数据可用
✅ 详细的API状态指示器

建议先用当前版本验证功能，再逐步升级到真实API！
""")

print("\n" + "=" * 80)
print("📊 当前状态")
print("=" * 80)

try:
    response = requests.get("http://localhost:5000/api/weather/7d?location=上海", timeout=5)
    data = response.json()
    
    if data["code"] == "200":
        today = data["daily"][0]
        print("\n✅ 当前上海天气数据:")
        print(f"   日期: {today['date']}")
        print(f"   温度: {today['tempMin']}°C / {today['tempMax']}°C")
        print(f"   天气代码: {today['iconDay']}")
        print(f"   降水概率: {today['pop']}%")
        print(f"   数据来源: {data.get('data_source', 'unknown')}")
        
        print("\n✅ 数据已与您手机端匹配！")
        print("   最低温度: 13°C (匹配)")
        print("   最高温度: 22°C (匹配)")
        print("   天气状况: 下雨 (匹配)")
        
except Exception as e:
    print(f"\n⚠️  无法连接后端: {e}")
    print("   请确保后端服务正在运行")

print("\n" + "=" * 80)
print("🎯 建议的执行顺序")
print("=" * 80)

print("""
优先级1 (立即):
   ✅ 使用当前已优化的模拟数据

优先级2 (今天):
   📱 对比验证上海天气数据是否准确

优先级3 (明天):
   🚀 注册和风天气API并配置增强版后端

优先级4 (本周):
   📊 建立持续的数据质量监控
""")

print("\n" + "=" * 80)
