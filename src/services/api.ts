import type { WeatherApiResponse, CityLookupResponse, WeatherData } from '../types';
import { getWeatherFromCode, generateMockWeather } from '../utils/weather';

const API_BASE_URL = '/api';
const REQUEST_TIMEOUT = 5000;

async function fetchWithTimeout(url: string, options: RequestInit = {}, timeout = REQUEST_TIMEOUT): Promise<Response> {
  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), timeout);
  
  try {
    const response = await fetch(url, {
      ...options,
      signal: controller.signal
    });
    clearTimeout(timeoutId);
    return response;
  } catch (error) {
    clearTimeout(timeoutId);
    if (error instanceof Error && error.name === 'AbortError') {
      throw new Error('请求超时');
    }
    throw error;
  }
}

export async function getWeather7d(location: string): Promise<WeatherApiResponse | null> {
  try {
    const response = await fetchWithTimeout(
      `${API_BASE_URL}/weather/7d?location=${encodeURIComponent(location)}`
    );
    
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    
    return await response.json();
  } catch (error) {
    console.warn('获取天气数据失败:', error);
    return null;
  }
}

export async function lookupCity(location: string): Promise<CityLookupResponse | null> {
  try {
    const response = await fetchWithTimeout(
      `${API_BASE_URL}/city/lookup?location=${encodeURIComponent(location)}`,
      {},
      3000
    );
    
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    
    return await response.json();
  } catch (error) {
    console.warn('城市查询失败:', error);
    return null;
  }
}

export async function checkApiStatus(): Promise<{ online: boolean; message: string }> {
  try {
    const response = await fetchWithTimeout(
      `${API_BASE_URL}/weather/7d?location=北京`,
      {},
      2000
    );
    
    if (response.ok) {
      return {
        online: true,
        message: '天气API状态：✅ 在线 - 真实天气数据可用'
      };
    }
    throw new Error('API返回非200状态');
  } catch (error) {
    return {
      online: false,
      message: '天气API状态：🔧 离线 - 使用高质量模拟数据'
    };
  }
}

export async function getWeatherData(
  cityName: string, 
  date: Date, 
  useMock: boolean = false
): Promise<WeatherData> {
  if (useMock) {
    return generateMockWeather(cityName, date);
  }

  try {
    const response = await getWeather7d(cityName);
    
    if (response && response.code === '200' && response.daily) {
      const today = new Date();
      today.setHours(0, 0, 0, 0);
      const targetDate = new Date(date);
      targetDate.setHours(0, 0, 0, 0);
      const daysDiff = Math.floor((targetDate.getTime() - today.getTime()) / (1000 * 60 * 60 * 24));

      if (daysDiff >= 0 && daysDiff < response.daily.length) {
        const dayData = response.daily[daysDiff];
        const weatherCode = dayData.iconDay || '999';
        const weatherInfo = getWeatherFromCode(weatherCode);

        return {
          weather: {
            icon: weatherInfo.icon,
            name: weatherInfo.name,
            accuracy: weatherInfo.accuracy
          },
          highTemp: Math.round(parseFloat(dayData.tempMax)),
          lowTemp: Math.round(parseFloat(dayData.tempMin)),
          accuracy: weatherInfo.accuracy,
          precipProb: dayData.pop ? parseInt(dayData.pop) : weatherInfo.accuracy
        };
      }
    }
    
    throw new Error('无法获取有效天气数据');
  } catch (error) {
    console.warn('使用模拟天气数据:', error);
    return generateMockWeather(cityName, date);
  }
}
