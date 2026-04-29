#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
查找和风天气正确的API端点
"""

import requests
import json

QWEATHER_API_KEY = '3c74256b2d0e4b3598bbec5fc486dc5a'

def print_section(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")

def test_api_config(name, geo_host, weather_host):
    print(f"\n测试配置: {name}")
    print(f"  Geo API: {geo_host}")
    print(f"  Weather API: {weather_host}")
    
    results = {
        'name': name,
        'geo_ok': False,
        'weather_ok': False,
        'location_id': None
    }
    
    # 测试城市查询
    try:
        geo_url = f'https://{geo_host}/v2/city/lookup'
        response = requests.get(geo_url, params={'location': '北京', 'key': QWEATHER_API_KEY}, timeout=10)
        print(f"  城市查询状态: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            if data.get('code') == '200' and data.get('location'):
                results['geo_ok'] = True
                results['location_id'] = data['location'][0]['id']
                print(f"  ✅ 城市查询成功: {data['location'][0]['name']} (ID: {results['location_id']})")
    
    except Exception as e:
        print(f"  ❌ 城市查询异常: {e}")
    
    # 测试天气查询
    if results['location_id']:
        try:
            weather_url = f'https://{weather_host}/v7/weather/7d'
            response = requests.get(weather_url, params={'location': results['location_id'], 'key': QWEATHER_API_KEY}, timeout=10)
            print(f"  天气查询状态: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                if data.get('code') == '200' and data.get('daily'):
                    results['weather_ok'] = True
                    print(f"  ✅ 天气查询成功: {len(data['daily'])}天预报")
    
        except Exception as e:
            print(f"  ❌ 天气查询异常: {e}")
    
    return results

def main():
    print("""
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║           🔍 查找正确的和风天气API端点                          ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
    """)
    
    configs = [
        ('开发版API', 'geoapi.qweather.com', 'devapi.qweather.com'),
        ('免费版API', 'geoapi.qweather.com', 'api.qweather.com'),
        ('商业版API', 'api.qweather.com', 'api.qweather.com'),
        ('混合配置1', 'geoapi.qweather.com', 'api.qweather.com'),
        ('混合配置2', 'api.qweather.com', 'api.qweather.com'),
    ]
    
    working_config = None
    
    for name, geo_host, weather_host in configs:
        result = test_api_config(name, geo_host, weather_host)
        if result['geo_ok'] and result['weather_ok']:
            working_config = result
            working_config['geo_host'] = geo_host
            working_config['weather_host'] = weather_host
            print(f"\n🎉 找到工作的配置: {name}")
            break
    
    print_section("总结")
    
    if working_config:
        print(f"\n✅ 推荐配置:")
        print(f"   Geo API Host: {working_config['geo_host']}")
        print(f"   Weather API Host: {working_config['weather_host']}")
        print(f"\n💡 需要更新 server.py 中的API端点配置")
    else:
        print(f"\n⚠️  未找到完全工作的配置")
        print(f"\n💡 建议:")
        print(f"   1. 检查API密钥是否有效")
        print(f"   2. 确认API密钥是否有访问权限")
        print(f"   3. 查看和风天气官方文档: https://dev.qweather.com/")

if __name__ == '__main__':
    main()
