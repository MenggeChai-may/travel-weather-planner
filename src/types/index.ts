export interface Itinerary {
  id: number;
  city: string;
  startDate: Date;
  endDate: Date;
  color: string;
}

export interface WeatherInfo {
  icon: string;
  name: string;
  accuracy: number;
}

export interface WeatherData {
  weather: WeatherInfo;
  highTemp: number;
  lowTemp: number;
  accuracy: number;
  precipProb: number;
}

export interface WeatherCache {
  [key: string]: WeatherData;
}

export interface LoadingProgress {
  total: number;
  completed: number;
  failed: number;
}

export interface DailyWeather {
  date: string;
  tempMax: string;
  tempMin: string;
  iconDay: string;
  pop: string;
}

export interface WeatherApiResponse {
  code: string;
  message: string;
  daily: DailyWeather[];
  data_source: string;
}

export interface CityLocation {
  name: string;
  lat: number;
  lon: number;
}

export interface CityLookupResponse {
  code: string;
  location: CityLocation[];
}
