#!/usr/bin/env python3
# API调用有效性全面验证脚本

import requests
import json
import time
from datetime import datetime

print("=" * 120)
print("🔍 API调用有效性全面验证")
print("=" * 120)

# 测试配置
TEST_CONFIG = {
    "backend_api": "http://127.0.0.1:5000/api/weather/7d",
    "hefeng_api": "https://je359gfj22.re.qweatherapi.com/v7/weather/7d",
    "jwt_token": "eyJhbGciOiJFZERTQSIsImtpZCI6IkNKNTlCUkJXQTciLCJ0eXAiOiJKV1QifQ.eyJzdWIiOiIzNUtYMkFCQVdOIiwiaWF0IjoxNzc3MzYzODYzLCJleHAiOjIwOTI3MjM4OTN9.7c_gY20rDzhmuLLUsWzdJ3sGDyobvUqGyQJGUnFqEhT_D_lQzqlSWA32PByJiAiMN_FXUEeTtVqJgEhVFj2DCQ",
    "test_locations": ["北京", "上海", "广州", "深圳", "杭州", "成都"]
}

test_results = []

def log(message, level="INFO"):
    """带时间戳的日志"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
    print(f"[{timestamp}] [{level}] {message}")
    test_results.append({"timestamp": timestamp, "level": level, "message": message})

def test_backend_api(location, test_id):
    """测试后端API"""
    log(f"\n{'='*100}", "TEST")
    log(f"📋 测试 {test_id}: 后端API - {location}", "TEST")
    log(f"{'='*100}", "TEST")
    
    start_time = time.time()
    success = False
    
    try:
        url = f"{TEST_CONFIG['backend_api']}?location={location}"
        log(f"📡 请求URL: {url}", "INFO")
        
        response = requests.get(url, timeout=10)
        elapsed = (time.time() - start_time) * 1000
        
        log(f"✅ 状态码: {response.status_code}", "INFO")
        log(f"⏱️  耗时: {elapsed:.2f}ms", "INFO")
        log(f"📋 响应头: {dict(response.headers)}", "DEBUG")
        
        try:
            data = response.json()
            log(f"📊 响应数据: {json.dumps(data, ensure_ascii=False)[:500]}...", "INFO")
            
            if response.status_code == 200 and data.get("code") == "200":
                log(f"🎉 测试成功！数据来源: {data.get('data_source')}", "SUCCESS")
                
                if data.get("data_source") == "mock":
                    log(f"⚠️  当前使用Mock数据！", "WARNING")
                
                success = True
            else:
                log(f"❌ 响应异常", "ERROR")
                
        except Exception as e:
            log(f"❌ JSON解析失败: {e}", "ERROR")
            log(f"📄 原始响应: {response.text[:500]}", "ERROR")
            
    except requests.exceptions.Timeout:
        log(f"❌ 请求超时", "ERROR")
    except requests.exceptions.ConnectionError:
        log(f"❌ 网络连接错误", "ERROR")
    except Exception as e:
        log(f"❌ 请求失败: {e}", "ERROR")
        import traceback
        log(f"📋 Stacktrace: {traceback.format_exc()}", "ERROR")
    
    return success

def test_hefeng_api(location_id, location_name, test_id):
    """测试和风天气API"""
    log(f"\n{'='*100}", "TEST")
    log(f"📋 测试 {test_id}: 和风天气API - {location_name}", "TEST")
    log(f"{'='*100}", "TEST")
    
    start_time = time.time()
    success = False
    
    try:
        url = f"{TEST_CONFIG['hefeng_api']}?location={location_id}"
        headers = {
            "Authorization": f"Bearer {TEST_CONFIG['jwt_token']}",
            "Accept": "application/json"
        }
        
        log(f"📡 请求URL: {url}", "INFO")
        log(f"📋 请求头: {headers}", "INFO")
        
        response = requests.get(url, params={"location": location_id}, headers=headers, timeout=15)
        elapsed = (time.time() - start_time) * 1000
        
        log(f"✅ 状态码: {response.status_code}", "INFO")
        log(f"⏱️  耗时: {elapsed:.2f}ms", "INFO")
        log(f"📋 响应头: {dict(response.headers)}", "DEBUG")
        
        try:
            data = response.json()
            log(f"📊 响应数据: {json.dumps(data, ensure_ascii=False)[:500]}...", "INFO")
            
            if response.status_code == 200 and data.get("code") == "200":
                log(f"🎉 和风天气API调用成功！", "SUCCESS")
                success = True
            else:
                log(f"❌ 和风天气API返回错误: {data.get('code')}", "ERROR")
                
        except Exception as e:
            log(f"❌ JSON解析失败: {e}", "ERROR")
            log(f"📄 原始响应: {response.text[:500]}", "ERROR")
            
    except requests.exceptions.Timeout:
        log(f"❌ 请求超时", "ERROR")
    except requests.exceptions.ConnectionError:
        log(f"❌ 网络连接错误", "ERROR")
    except Exception as e:
        log(f"❌ 请求失败: {e}", "ERROR")
        import traceback
        log(f"📋 Stacktrace: {traceback.format_exc()}", "ERROR")
    
    return success

def test_backend_status(test_id):
    """测试后端状态"""
    log(f"\n{'='*100}", "TEST")
    log(f"📋 测试 {test_id}: 后端服务状态", "TEST")
    log(f"{'='*100}", "TEST")
    
    try:
        response = requests.get("http://127.0.0.1:5000/api/status", timeout=5)
        data = response.json()
        
        log(f"📊 后端状态: {json.dumps(data, indent=4, ensure_ascii=False)}", "INFO")
        
        if data.get("status") == "ok":
            log(f"✅ 后端服务正常", "SUCCESS")
            return True
        else:
            log(f"❌ 后端服务异常", "ERROR")
            return False
            
    except Exception as e:
        log(f"❌ 状态检查失败: {e}", "ERROR")
        return False

# 主要测试流程
log("=" * 120, "INFO")
log("🚀 开始API调用有效性全面验证", "INFO")
log(f"⏰ 开始时间: {datetime.now()}", "INFO")
log("=" * 120, "INFO")

# 测试1: 后端状态
status_ok = test_backend_status("1.0")

# 测试2: 多个城市的后端API
location_to_id = {
    "北京": "101010100",
    "上海": "101020100",
    "广州": "101280101",
    "深圳": "101280601",
    "杭州": "101210101",
    "成都": "101270101"
}

backend_success = 0
for i, location in enumerate(TEST_CONFIG['test_locations'], 1):
    if test_backend_api(location, f"2.{i}"):
        backend_success += 1

# 测试3: 和风天气API（上海）
log(f"\n{'='*120}", "INFO")
log("🔍 测试和风天气API直接调用", "INFO")
hefeng_success = test_hefeng_api("101020100", "上海", "3.1")

# 生成报告
log(f"\n{'='*120}", "REPORT")
log("📊 测试总结报告", "REPORT")
log(f"{'='*120}", "REPORT")
log(f"⏰ 结束时间: {datetime.now()}", "REPORT")
log(f"✅ 后端状态检查: {'成功' if status_ok else '失败'}", "REPORT")
log(f"✅ 后端API测试: {backend_success}/{len(TEST_CONFIG['test_locations'])} 成功", "REPORT")
log(f"✅ 和风天气API: {'成功' if hefeng_success else '失败'}", "REPORT")

# 保存详细日志
log_file = f"/Users/bytedance/Documents/trae_projects/learn_first/backend/api_test_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
with open(log_file, "w", encoding="utf-8") as f:
    json.dump(test_results, f, ensure_ascii=False, indent=2)

log(f"\n📝 详细日志已保存到: {log_file}", "INFO")
log(f"\n{'='*120}", "INFO")
