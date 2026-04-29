import { useState, useRef, useCallback } from 'react';
import { Plus, Play, CloudSun } from 'lucide-react';
import ApiStatusBar from './components/ApiStatusBar';
import ItineraryForm from './components/ItineraryForm';
import Timeline from './components/Timeline';
import ExportButtons from './components/ExportButtons';
import LoadingProgress from './components/LoadingProgress';
import { getWeatherData } from './services/api';
import { getDatesInRange, getCacheKey } from './utils/date';
import { COLORS } from './constants';
import type { Itinerary, WeatherCache, LoadingProgress as LoadingProgressType } from './types';

function App() {
  const [forms, setForms] = useState<number[]>([1]);
  const [formData, setFormData] = useState<Record<number, Partial<Itinerary>>>({});
  const [itineraries, setItineraries] = useState<Itinerary[]>([]);
  const [weatherCache, setWeatherCache] = useState<WeatherCache>({});
  const [loading, setLoading] = useState(false);
  const [progress, setProgress] = useState<LoadingProgressType>({ total: 0, completed: 0, failed: 0 });
  const [useMock, setUseMock] = useState(false);
  const timelineRef = useRef<HTMLDivElement>(null);
  const nextIdRef = useRef(2);

  const addForm = () => {
    setForms([...forms, nextIdRef.current]);
    nextIdRef.current += 1;
  };

  const removeForm = (id: number) => {
    if (forms.length > 1) {
      setForms(forms.filter((formId) => formId !== id));
      const newFormData = { ...formData };
      delete newFormData[id];
      setFormData(newFormData);
    }
  };

  const updateFormData = useCallback((id: number, data: Partial<Itinerary>) => {
    setFormData((prev) => ({
      ...prev,
      [id]: { ...prev[id], ...data }
    }));
  }, []);

  const generateItineraries = async () => {
    const newItineraries: Itinerary[] = [];
    let hasError = false;

    forms.forEach((formId) => {
      const data = formData[formId];
      if (!data?.city) {
        alert(`请为行程 ${formId} 选择一个城市`);
        hasError = true;
        return;
      }
      if (!data?.startDate || !data?.endDate) {
        alert(`请为行程 ${formId} 选择日期`);
        hasError = true;
        return;
      }
      if (data.startDate > data.endDate) {
        alert(`行程 ${formId} 的开始日期不能晚于结束日期`);
        hasError = true;
        return;
      }

      newItineraries.push({
        id: Date.now() + formId,
        city: data.city,
        startDate: data.startDate,
        endDate: data.endDate,
        color: COLORS[(formId - 1) % COLORS.length]
      });
    });

    if (hasError || newItineraries.length === 0) return;

    setItineraries(newItineraries);
    setLoading(true);

    // Calculate total requests
    let totalRequests = 0;
    newItineraries.forEach((itinerary) => {
      const dates = getDatesInRange(itinerary.startDate, itinerary.endDate);
      totalRequests += dates.length;
    });

    setProgress({ total: totalRequests, completed: 0, failed: 0 });

    // Fetch weather data
    const newCache: WeatherCache = { ...weatherCache };
    let completed = 0;
    let failed = 0;

    const promises: Promise<void>[] = [];

    newItineraries.forEach((itinerary) => {
      const dates = getDatesInRange(itinerary.startDate, itinerary.endDate);
      dates.forEach((date) => {
        const cacheKey = getCacheKey(itinerary.city, date);
        
        if (newCache[cacheKey]) {
          completed++;
          setProgress((prev) => ({ ...prev, completed }));
          return;
        }

        const promise = getWeatherData(itinerary.city, date, useMock)
          .then((weather) => {
            newCache[cacheKey] = weather;
            completed++;
            setProgress((prev) => ({ ...prev, completed }));
          })
          .catch(() => {
            failed++;
            completed++;
            setProgress((prev) => ({ ...prev, completed, failed }));
          });

        promises.push(promise);
      });
    });

    // Wait for all requests with timeout
    await Promise.race([
      Promise.all(promises),
      new Promise((_, reject) => setTimeout(() => reject(new Error('Timeout')), 15000))
    ]).catch(() => {
      console.warn('Some weather requests timed out');
    });

    setWeatherCache(newCache);
    setLoading(false);

    // Reset forms
    setForms([nextIdRef.current]);
    setFormData({});
    nextIdRef.current += 1;
  };

  const removeItinerary = (id: number) => {
    setItineraries(itineraries.filter((i) => i.id !== id));
  };

  return (
    <div className="min-h-screen pb-12">
      <ApiStatusBar />

      <div className="max-w-[980px] mx-auto px-5 pt-20">
        {/* Header */}
        <div className="text-center mb-8">
          <div className="flex items-center justify-center gap-3 mb-2">
            <CloudSun className="w-10 h-10 text-ios-blue" />
            <h1 className="text-4xl font-bold text-ios-gray-900">旅行天气规划器</h1>
          </div>
          <p className="text-ios-gray-500 text-lg">轻松规划您的旅程，掌握目的地天气</p>
        </div>

        {/* Step 1: Add Itineraries */}
        <div className="bg-white rounded-ios p-6 shadow-ios mb-6">
          <div className="flex items-center gap-2 mb-4">
            <div className="w-8 h-8 bg-ios-blue text-white rounded-full flex items-center justify-center font-bold text-sm">
              1
            </div>
            <h2 className="text-xl font-bold text-ios-gray-900">添加行程</h2>
          </div>

          {forms.map((formId) => (
            <ItineraryForm
              key={formId}
              id={formId}
              onRemove={removeForm}
              onChange={updateFormData}
            />
          ))}

          <button
            onClick={addForm}
            className="flex items-center gap-2 px-5 py-3 bg-ios-teal text-white font-semibold rounded-ios-sm hover:opacity-90 transition-opacity"
          >
            <Plus className="w-5 h-5" />
            添加更多行程
          </button>
        </div>

        {/* Step 2: Generate */}
        <div className="bg-gradient-to-r from-ios-blue to-ios-indigo rounded-ios p-6 mb-6 text-center">
          <div className="flex items-center justify-center gap-2 mb-4">
            <div className="w-8 h-8 bg-white text-ios-blue rounded-full flex items-center justify-center font-bold text-sm">
              2
            </div>
            <h2 className="text-xl font-bold text-white">生成行程时间线</h2>
          </div>
          
          <button
            onClick={generateItineraries}
            disabled={loading}
            className="inline-flex items-center gap-2 px-8 py-4 bg-white text-ios-blue font-bold text-lg rounded-ios-sm hover:shadow-ios-lg transition-all disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {loading ? (
              <>
                <div className="w-5 h-5 border-2 border-ios-blue/30 border-t-ios-blue rounded-full animate-spin-ios" />
                生成中...
              </>
            ) : (
              <>
                <Play className="w-5 h-5" />
                生成行程时间线
              </>
            )}
          </button>

          {loading && (
            <div className="mt-4">
              <button
                onClick={() => setUseMock(true)}
                className="text-white/80 text-sm underline hover:text-white"
              >
                使用模拟数据加速
              </button>
            </div>
          )}
        </div>

        {/* Step 3: View Timeline */}
        <div className="bg-white rounded-ios p-6 shadow-ios mb-6">
          <div className="flex items-center gap-2 mb-4">
            <div className="w-8 h-8 bg-ios-blue text-white rounded-full flex items-center justify-center font-bold text-sm">
              3
            </div>
            <h2 className="text-xl font-bold text-ios-gray-900">查看天气时间线</h2>
          </div>

          <div ref={timelineRef}>
            {loading ? (
              <LoadingProgress progress={progress} />
            ) : (
              <Timeline
                itineraries={itineraries}
                weatherCache={weatherCache}
                onRemoveItinerary={removeItinerary}
              />
            )}
          </div>
        </div>

        {/* Step 4: Export */}
        <div className="bg-white rounded-ios p-6 shadow-ios">
          <div className="flex items-center gap-2 mb-4">
            <div className="w-8 h-8 bg-ios-blue text-white rounded-full flex items-center justify-center font-bold text-sm">
              4
            </div>
            <h2 className="text-xl font-bold text-ios-gray-900">导出数据</h2>
          </div>

          <ExportButtons
            itineraries={itineraries}
            weatherCache={weatherCache}
            timelineRef={timelineRef}
          />
        </div>
      </div>
    </div>
  );
}

export default App;
