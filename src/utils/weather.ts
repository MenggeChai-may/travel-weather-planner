import type { WeatherData, WeatherInfo } from '../types';
import { WEATHER_CODE_MAP } from '../constants';

export function getWeatherFromCode(code: string): WeatherInfo {
  return WEATHER_CODE_MAP[code] || WEATHER_CODE_MAP['999'];
}

export function generateMockWeather(cityName: string, date: Date): WeatherData {
  const baseTemp = getCityBaseTemp(cityName);
  const seed = cityName.charCodeAt(0) + cityName.charCodeAt(1) + date.getMonth() * 100 + date.getDate();
  const tempVariation = Math.sin(date.getDate() / 7 * Math.PI) * 6;
  const highTemp = Math.round(baseTemp + tempVariation + (Math.sin(seed) * 3));
  const lowTemp = Math.round(baseTemp + tempVariation - 8 + (Math.cos(seed) * 2));

  const weatherTypes = [
    { icon: '☀️', name: '晴天', accuracy: 95, minTemp: 15, maxTemp: 40, precipProb: 5 },
    { icon: '⛅', name: '多云', accuracy: 88, minTemp: 10, maxTemp: 35, precipProb: 15 },
    { icon: '🌤️', name: '少云', accuracy: 90, minTemp: 12, maxTemp: 38, precipProb: 10 },
    { icon: '🌧️', name: '雨天', accuracy: 75, minTemp: 5, maxTemp: 30, precipProb: 80 },
    { icon: '⛈️', name: '雷暴', accuracy: 70, minTemp: 15, maxTemp: 35, precipProb: 90 },
    { icon: '🌨️', name: '小雪', accuracy: 70, minTemp: -5, maxTemp: 5, precipProb: 75 },
    { icon: '❄️', name: '大雪', accuracy: 65, minTemp: -10, maxTemp: 2, precipProb: 85 },
    { icon: '🌥️', name: '阴天', accuracy: 82, minTemp: 8, maxTemp: 32, precipProb: 25 }
  ];

  const suitableWeathers = weatherTypes.filter(w => 
    highTemp >= w.minTemp && highTemp <= w.maxTemp && lowTemp >= w.minTemp && lowTemp <= w.maxTemp
  );

  let selectedWeather;
  if (suitableWeathers.length > 0) {
    selectedWeather = suitableWeathers[seed % suitableWeathers.length];
  } else {
    selectedWeather = weatherTypes[seed % weatherTypes.length];
  }

  const daysFromToday = Math.floor((date.getTime() - new Date().getTime()) / (1000 * 60 * 60 * 24));
  let accuracy = selectedWeather.accuracy - daysFromToday * 2;
  accuracy = Math.max(50, Math.round(accuracy));

  return {
    weather: {
      icon: selectedWeather.icon,
      name: selectedWeather.name,
      accuracy
    },
    highTemp,
    lowTemp,
    accuracy,
    precipProb: selectedWeather.precipProb
  };
}

function getCityBaseTemp(cityName: string): number {
  let temp = 18;
  for (let i = 0; i < cityName.length; i++) {
    temp += cityName.charCodeAt(i) % 10;
  }
  return Math.max(5, Math.min(28, temp));
}
