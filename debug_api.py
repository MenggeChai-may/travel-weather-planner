#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
和风天气API调试脚本
测试不同的API端点和参数组合
"""

import requests
import json

QWEATHER_API_KEY = '3c74256b2d0e4b3598bbec5fc486dc5a'

def print_section(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")

def test_endpoint(name, url, params):
    print(f"\n测试: {name}")
    print(f"URL: {url}")
    
    try:
        response = requests.get(url, params=params, timeout=10)
        print(f"状态码: {response.status_code}")
        print(f"响应头: {dict(response.headers)}")
        
        try:
            data = response.json()
            print(f"响应JSON:")
            print(json.dumps(data, indent=2, ensure_ascii=False))
            return data
        except:
            print(f"响应文本: {response.text[:500]}")
            return None
            
    except Exception as e:
        print(f"请求异常: {e}")
        return None

def main():
    print("""
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║           🔍 和风天气API端点调试                               ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
    """)
    
    test_city = '北京'
    
    print_section("测试1: 城市查询 - 各种URL格式")
    
    endpoints = [
        ('标准城市查询 (v2)', 'https://geoapi.qweather.com/v2/city/lookup', {'location': test_city, 'key': QWEATHER_API_KEY}),
        ('城市查询 (v1)', 'https://geoapi.qweather.com/v1/city/lookup', {'location': test_city, 'key': QWEATHER_API_KEY}),
        ('城市查询 (无版本)', 'https://geoapi.qweather.com/city/lookup', {'location': test_city, 'key': QWEATHER_API_KEY}),
    ]
    
    for name, url, params in endpoints:
        test_endpoint(name, url, params)
    
    print_section("测试2: 天气查询 - 各种URL格式")
    
    weather_endpoints = [
        ('7天预报 (v7)', 'https://devapi.qweather.com/v7/weather/7d', {'location': '101010100', 'key': QWEATHER_API_KEY}),
        ('7天预报 (v1)', 'https://devapi.qweather.com/v1/weather/7d', {'location': '101010100', 'key': QWEATHER_API_KEY}),
        ('实时天气 (v7)', 'https://devapi.qweather.com/v7/weather/now', {'location': '101010100', 'key': QWEATHER_API_KEY}),
    ]
    
    for name, url, params in weather_endpoints:
        test_endpoint(name, url, params)
    
    print_section("测试3: 使用城市ID直接测试")
    
    # 使用已知的北京城市ID
    test_endpoint(
        "使用城市ID 101010100",
        'https://devapi.qweather.com/v7/weather/7d',
        {'location': '101010100', 'key': QWEATHER_API_KEY}
    )
    
    print_section("测试4: 检查API密钥格式")
    
    print(f"API密钥长度: {len(QWEATHER_API_KEY)}")
    print(f"API密钥格式: {QWEATHER_API_KEY[:8]}...{QWEATHER_API_KEY[-4:]}")
    print(f"API密钥字符类型: {'数字字母混合' if QWEATHER_API_KEY.isalnum() else '包含特殊字符'}")

if __name__ == '__main__':
    main()
