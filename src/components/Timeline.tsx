import { useRef } from 'react';
import { MapPin, ChevronLeft, ChevronRight, Droplets } from 'lucide-react';
import { formatDate, formatDateRange } from '../utils/date';
import type { Itinerary, WeatherCache } from '../types';

interface TimelineProps {
  itineraries: Itinerary[];
  weatherCache: WeatherCache;
  onRemoveItinerary: (id: number) => void;
}

export default function Timeline({ itineraries, weatherCache, onRemoveItinerary }: TimelineProps) {
  const scrollRef = useRef<HTMLDivElement>(null);

  const scroll = (direction: 'left' | 'right') => {
    if (scrollRef.current) {
      const scrollAmount = 320;
      scrollRef.current.scrollBy({
        left: direction === 'left' ? -scrollAmount : scrollAmount,
        behavior: 'smooth'
      });
    }
  };

  const sortedItineraries = [...itineraries].sort((a, b) => a.startDate.getTime() - b.startDate.getTime());

  if (itineraries.length === 0) {
    return (
      <div className="text-center py-16 text-ios-gray-500">
        <div className="text-6xl mb-4">📅</div>
        <p className="text-lg">暂无行程，开始规划您的旅行吧！</p>
      </div>
    );
  }

  return (
    <div>
      <div
        ref={scrollRef}
        className="timeline-scroll flex overflow-x-auto gap-4 pb-4 px-2"
        style={{ scrollBehavior: 'smooth' }}
      >
        {sortedItineraries.map((itinerary, index) => {
          const dates: Date[] = [];
          const currentDate = new Date(itinerary.startDate);
          while (currentDate <= itinerary.endDate) {
            dates.push(new Date(currentDate));
            currentDate.setDate(currentDate.getDate() + 1);
          }

          return (
            <div
              key={itinerary.id}
              className="flex-shrink-0 w-[300px] relative"
            >
              <div
                className="rounded-ios p-5 shadow-ios"
                style={{
                  background: `linear-gradient(135deg, ${itinerary.color}15 0%, ${itinerary.color}08 100%)`,
                  borderLeft: `4px solid ${itinerary.color}`
                }}
              >
                <div className="flex justify-between items-start mb-3">
                  <div className="flex items-center gap-2">
                    <MapPin className="w-5 h-5" style={{ color: itinerary.color }} />
                    <span className="text-lg font-bold text-ios-gray-900">{itinerary.city}</span>
                  </div>
                  <button
                    onClick={() => onRemoveItinerary(itinerary.id)}
                    className="p-1.5 bg-ios-red text-white rounded-ios-sm hover:bg-opacity-90 transition-colors"
                  >
                    <span className="sr-only">删除</span>
                    <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                    </svg>
                  </button>
                </div>

                <div className="bg-white/60 rounded-ios-sm px-3 py-2 mb-4">
                  <span className="text-sm font-medium text-ios-gray-700">
                    {formatDateRange(itinerary.startDate, itinerary.endDate)}
                  </span>
                </div>

                <div className="flex gap-2 overflow-x-auto pb-2">
                  {dates.map((date, dateIndex) => {
                    const cacheKey = `${itinerary.city}_${date.toISOString().split('T')[0]}`;
                    const weather = weatherCache[cacheKey];
                    const dateInfo = formatDate(date);

                    return (
                      <div
                        key={dateIndex}
                        className="flex-shrink-0 w-[100px] bg-white rounded-ios-sm p-3 text-center shadow-ios hover:shadow-ios-lg transition-shadow"
                      >
                        <div className="text-xs font-bold text-ios-gray-900 mb-1">
                          {dateInfo.dayName}
                        </div>
                        <div className="text-xs text-ios-gray-500 mb-2">
                          {dateInfo.fullDate}
                        </div>
                        {weather ? (
                          <>
                            <div className="text-3xl mb-1">{weather.weather.icon}</div>
                            <div className="text-sm font-bold text-ios-blue mb-1">
                              {weather.highTemp}°/{weather.lowTemp}°
                            </div>
                            <div className="text-xs text-ios-gray-500 mb-1">
                              {weather.weather.name}
                            </div>
                            <div className="flex items-center justify-center gap-1 text-xs text-ios-teal">
                              <Droplets className="w-3 h-3" />
                              <span>{weather.precipProb}%</span>
                            </div>
                          </>
                        ) : (
                          <div className="text-xs text-ios-gray-400">加载中...</div>
                        )}
                      </div>
                    );
                  })}
                </div>
              </div>

              {index < sortedItineraries.length - 1 && (
                <div className="absolute top-1/2 -right-3 transform -translate-y-1/2 z-10">
                  <div className="flex items-center">
                    <div
                      className="w-6 h-0.5"
                      style={{ background: `linear-gradient(90deg, ${itinerary.color}, ${sortedItineraries[index + 1].color})` }}
                    />
                    <ChevronRight className="w-5 h-5 text-ios-blue" />
                  </div>
                </div>
              )}
            </div>
          );
        })}
      </div>

      <div className="flex justify-center gap-3 mt-6">
        <button
          onClick={() => scroll('left')}
          className="w-12 h-12 bg-white border-2 border-ios-blue text-ios-blue rounded-full flex items-center justify-center hover:bg-ios-blue hover:text-white transition-all shadow-ios hover:shadow-ios-lg"
        >
          <ChevronLeft className="w-6 h-6" />
        </button>
        <button
          onClick={() => scroll('right')}
          className="w-12 h-12 bg-white border-2 border-ios-blue text-ios-blue rounded-full flex items-center justify-center hover:bg-ios-blue hover:text-white transition-all shadow-ios hover:shadow-ios-lg"
        >
          <ChevronRight className="w-6 h-6" />
        </button>
      </div>
    </div>
  );
}
