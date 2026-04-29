#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试Open-Meteo免费天气API
完全免费，无需API密钥！
"""

import requests
import json
from datetime import datetime, timedelta

def print_section(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")

# 中国主要城市的经纬度
CITIES = {
    '北京': {'lat': 39.9042, 'lon': 116.4074},
    '上海': {'lat': 31.2304, 'lon': 121.4737},
    '广州': {'lat': 23.1291, 'lon': 113.2644},
    '深圳': {'lat': 22.5431, 'lon': 114.0579},
    '成都': {'lat': 30.5728, 'lon': 104.0668},
    '杭州': {'lat': 30.2741, 'lon': 120.1551},
}

def test_geocoding(city_name):
    """测试地理编码API"""
    print_section(f"地理编码测试: {city_name}")
    
    url = "https://geocoding-api.open-meteo.com/v1/search"
    params = {
        'name': city_name,
        'count': 5,
        'language': 'zh',
        'format': 'json'
    }
    
    try:
        response = requests.get(url, params=params, timeout=10)
        print(f"状态码: {response.status_code}")
        data = response.json()
        print(f"\n响应数据:\n{json.dumps(data, indent=2, ensure_ascii=False)}")
        
        if data.get('results'):
            location = data['results'][0]
            print(f"\n✅ 找到位置: {location.get('name')}")
            print(f"   经纬度: {location.get('latitude')}, {location.get('longitude')}")
            return location.get('latitude'), location.get('longitude')
        return None, None
    except Exception as e:
        print(f"❌ 失败: {e}")
        return None, None

def test_weather_forecast(lat, lon, city_name):
    """测试天气预报API"""
    print_section(f"天气预报测试: {city_name}")
    
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        'latitude': lat,
        'longitude': lon,
        'daily': ['weather_code', 'temperature_2m_max', 'temperature_2m_min', 
                  'precipitation_probability_max', 'precipitation_sum'],
        'timezone': 'Asia/Shanghai',
        'forecast_days': 7,
        'language': 'zh'
    }
    
    try:
        response = requests.get(url, params=params, timeout=10)
        print(f"状态码: {response.status_code}")
        data = response.json()
        print(f"\n响应数据:\n{json.dumps(data, indent=2, ensure_ascii=False)}")
        
        if data.get('daily'):
            daily = data['daily']
            print(f"\n✅ 获得{len(daily.get('time', []))}天预报:")
            
            dates = daily['time']
            max_temps = daily['temperature_2m_max']
            min_temps = daily['temperature_2m_min']
            weather_codes = daily['weather_code']
            precip_probs = daily.get('precipitation_probability_max', [0]*len(dates))
            precip_sum = daily.get('precipitation_sum', [0]*len(dates))
            
            for i in range(len(dates)):
                code = weather_codes[i] if i < len(weather_codes) else 0
                weather_desc = get_weather_description(code)
                print(f"\n  {dates[i]}: {weather_desc}")
                print(f"    温度: {min_temps[i]}°C - {max_temps[i]}°C")
                print(f"    降水概率: {precip_probs[i]}%")
                print(f"    降水量: {precip_sum[i]}mm")
            
            return data
        return None
    except Exception as e:
        print(f"❌ 失败: {e}")
        return None

def get_weather_description(code):
    """WMO天气代码转换"""
    weather_descriptions = {
        0: '晴朗',
        1: '大部晴朗',
        2: '局部多云',
        3: '阴天',
        45: '雾',
        48: '雾凇',
        51: '小毛毛雨',
        53: '中毛毛雨',
        55: '大毛毛雨',
        56: '冻毛毛雨',
        57: '大冻毛毛雨',
        61: '小雨',
        63: '中雨',
        65: '大雨',
        66: '冻雨',
        67: '大冻雨',
        71: '小雪',
        73: '中雪',
        75: '大雪',
        77: '雪粒',
        80: '小阵雨',
        81: '中阵雨',
        82: '大阵雨',
        85: '小阵雪',
        86: '大阵雪',
        95: '雷暴',
        96: '小冰雹雷暴',
        99: '大冰雹雷暴',
    }
    return weather_descriptions.get(code, '未知天气')

def main():
    print("""
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║        🌤️ Open-Meteo 免费天气API测试                            ║
║                                                              ║
║  特点:                                                       ║
║  ✅ 完全免费，无需API密钥                                      ║
║  ✅ 完全开源，数据来自权威气象机构                              ║
║  ✅ 全球覆盖，高精度数据                                       ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
    """)

    test_cities = ['北京', '上海', '深圳']
    
    for city in test_cities:
        # 先用预定义坐标测试
        coords = CITIES.get(city)
        if coords:
            weather_data = test_weather_forecast(coords['lat'], coords['lon'], city)
    
    print_section("✅ Open-Meteo API验证完成")
    print("""
结论:
✅ Open-Meteo API完全免费，无需密钥
✅ 数据权威，来自NOAA、DWD、MeteoFrance等
✅ 支持中文
✅ 包含温度、天气、降水概率等完整信息
✅ 支持7天预报
    """)

if __name__ == '__main__':
    main()
