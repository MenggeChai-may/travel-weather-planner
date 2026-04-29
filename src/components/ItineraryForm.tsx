import { useState, useEffect, useRef } from 'react';
import flatpickr from 'flatpickr';
import { Chinese } from 'flatpickr/dist/l10n/zh.js';
import { MapPin, Calendar, X } from 'lucide-react';
import { POPULAR_CITIES, CHINA_CITIES } from '../constants';
import { getDateRange } from '../utils/date';
import type { Itinerary } from '../types';

interface ItineraryFormProps {
  id: number;
  onRemove: (id: number) => void;
  onChange: (id: number, data: Partial<Itinerary>) => void;
}

export default function ItineraryForm({ id, onRemove, onChange }: ItineraryFormProps) {
  const [city, setCity] = useState('');
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState<Array<{ province: string; city: string }>>([]);
  const [showResults, setShowResults] = useState(false);
  const startDateRef = useRef<HTMLInputElement>(null);
  const endDateRef = useRef<HTMLInputElement>(null);
  const startPickerRef = useRef<flatpickr.Instance | null>(null);
  const endPickerRef = useRef<flatpickr.Instance | null>(null);

  useEffect(() => {
    const { today, maxDate } = getDateRange();
    
    if (startDateRef.current) {
      startPickerRef.current = flatpickr(startDateRef.current, {
        locale: Chinese,
        dateFormat: 'Y-m-d',
        minDate: today,
        maxDate: maxDate,
        placeholder: '选择开始日期',
        onChange: (selectedDates) => {
          if (selectedDates[0]) {
            onChange(id, { startDate: selectedDates[0] });
            if (endPickerRef.current) {
              endPickerRef.current.set('minDate', selectedDates[0]);
            }
          }
        }
      });
    }

    if (endDateRef.current) {
      endPickerRef.current = flatpickr(endDateRef.current, {
        locale: Chinese,
        dateFormat: 'Y-m-d',
        minDate: today,
        maxDate: maxDate,
        placeholder: '选择结束日期',
        onChange: (selectedDates) => {
          if (selectedDates[0]) {
            onChange(id, { endDate: selectedDates[0] });
            if (startPickerRef.current) {
              startPickerRef.current.set('maxDate', selectedDates[0]);
            }
          }
        }
      });
    }

    return () => {
      startPickerRef.current?.destroy();
      endPickerRef.current?.destroy();
    };
  }, [id, onChange]);

  const handleSearch = (query: string) => {
    setSearchQuery(query);
    if (!query.trim()) {
      setSearchResults([]);
      setShowResults(false);
      return;
    }

    const results: Array<{ province: string; city: string }> = [];
    const queryLower = query.toLowerCase();

    Object.entries(CHINA_CITIES).forEach(([province, cities]) => {
      cities.forEach((cityName) => {
        if (cityName.toLowerCase().includes(queryLower)) {
          results.push({ province, city: cityName });
        }
      });
    });

    setSearchResults(results.slice(0, 8));
    setShowResults(results.length > 0);
  };

  const selectCity = (cityName: string) => {
    setCity(cityName);
    setSearchQuery(cityName);
    setShowResults(false);
    onChange(id, { city: cityName });
  };

  return (
    <div className="bg-ios-gray-50 rounded-ios-sm p-4 mb-4 border border-dashed border-ios-gray-300">
      <div className="flex justify-between items-center mb-4">
        <div className="flex items-center gap-2">
          <MapPin className="w-5 h-5 text-ios-blue" />
          <span className="font-semibold text-ios-gray-900">行程 {id}</span>
        </div>
        <button
          onClick={() => onRemove(id)}
          className="flex items-center gap-1 px-3 py-1.5 bg-ios-red text-white text-sm font-medium rounded-ios-sm hover:bg-opacity-90 transition-colors"
        >
          <X className="w-4 h-4" />
          删除
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div className="relative">
          <label className="block text-xs font-semibold text-ios-gray-600 uppercase tracking-wide mb-2">
            城市
          </label>
          <div className="relative">
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => handleSearch(e.target.value)}
              placeholder="搜索城市..."
              className="w-full px-4 py-3 bg-white border border-ios-gray-200 rounded-ios-sm text-ios-gray-900 placeholder-ios-gray-400 focus:outline-none focus:border-ios-blue focus:ring-2 focus:ring-ios-blue/20 transition-all"
            />
            {showResults && (
              <div className="absolute top-full left-0 right-0 mt-1 bg-white border border-ios-gray-200 rounded-ios-sm shadow-ios-lg max-h-48 overflow-y-auto z-20">
                {searchResults.map((result, index) => (
                  <div
                    key={index}
                    onClick={() => selectCity(result.city)}
                    className="px-4 py-3 cursor-pointer hover:bg-ios-gray-50 border-b border-ios-gray-100 last:border-0"
                  >
                    <span className="text-ios-gray-900">{result.city}</span>
                    <span className="text-ios-gray-500 text-sm ml-2">({result.province})</span>
                  </div>
                ))}
              </div>
            )}
          </div>
          <div className="flex flex-wrap gap-2 mt-3">
            {POPULAR_CITIES.map((cityName) => (
              <button
                key={cityName}
                onClick={() => selectCity(cityName)}
                className="px-3 py-1.5 bg-ios-blue text-white text-sm font-medium rounded-full hover:bg-opacity-90 transition-colors"
              >
                {cityName}
              </button>
            ))}
          </div>
        </div>

        <div>
          <label className="block text-xs font-semibold text-ios-gray-600 uppercase tracking-wide mb-2">
            日期范围
          </label>
          <div className="flex items-end gap-3">
            <div className="flex-1">
              <div className="relative">
                <Calendar className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-ios-gray-400" />
                <input
                  ref={startDateRef}
                  type="text"
                  placeholder="开始日期"
                  className="w-full pl-10 pr-4 py-3 bg-white border border-ios-gray-200 rounded-ios-sm text-ios-gray-900 placeholder-ios-gray-400 focus:outline-none focus:border-ios-blue focus:ring-2 focus:ring-ios-blue/20 transition-all"
                />
              </div>
            </div>
            <span className="text-ios-gray-500 font-medium mb-3">至</span>
            <div className="flex-1">
              <div className="relative">
                <Calendar className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-ios-gray-400" />
                <input
                  ref={endDateRef}
                  type="text"
                  placeholder="结束日期"
                  className="w-full pl-10 pr-4 py-3 bg-white border border-ios-gray-200 rounded-ios-sm text-ios-gray-900 placeholder-ios-gray-400 focus:outline-none focus:border-ios-blue focus:ring-2 focus:ring-ios-blue/20 transition-all"
                />
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
