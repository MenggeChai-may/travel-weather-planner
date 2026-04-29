import { useState } from 'react';
import html2canvas from 'html2canvas';
import { FileText, FileJson, Image as ImageIcon } from 'lucide-react';
import { formatDate, formatDateRange, getDatesInRange } from '../utils/date';
import type { Itinerary, WeatherCache } from '../types';

interface ExportButtonsProps {
  itineraries: Itinerary[];
  weatherCache: WeatherCache;
  timelineRef: React.RefObject<HTMLDivElement>;
}

export default function ExportButtons({ itineraries, weatherCache, timelineRef }: ExportButtonsProps) {
  const [exporting, setExporting] = useState<string | null>(null);

  const exportToText = () => {
    if (itineraries.length === 0) {
      alert('请先生成行程时间线');
      return;
    }

    let text = '旅行行程天气预报\n';
    text += '='.repeat(50) + '\n\n';

    const sortedItineraries = [...itineraries].sort((a, b) => a.startDate.getTime() - b.startDate.getTime());

    sortedItineraries.forEach((itinerary, index) => {
      const dates = getDatesInRange(itinerary.startDate, itinerary.endDate);
      text += `[行程 ${index + 1}]\n`;
      text += `📍 城市: ${itinerary.city}\n`;
      text += `📅 日期: ${formatDateRange(itinerary.startDate, itinerary.endDate)}\n\n`;

      dates.forEach((date) => {
        const cacheKey = `${itinerary.city}_${date.toISOString().split('T')[0]}`;
        const weather = weatherCache[cacheKey];
        const dateInfo = formatDate(date);

        if (weather) {
          text += `  ${dateInfo.dayName} ${dateInfo.fullDate}\n`;
          text += `    ${weather.weather.icon} ${weather.weather.name}\n`;
          text += `    🌡️ 温度: ${weather.lowTemp}°C ~ ${weather.highTemp}°C\n`;
          text += `    💧 降水概率: ${weather.precipProb}%\n`;
          text += `    📊 预报准确率: ${weather.accuracy}%\n\n`;
        }
      });

      text += '-'.repeat(50) + '\n\n';
    });

    downloadFile(text, '行程天气.txt', 'text/plain');
  };

  const exportToJSON = () => {
    if (itineraries.length === 0) {
      alert('请先生成行程时间线');
      return;
    }

    const sortedItineraries = [...itineraries].sort((a, b) => a.startDate.getTime() - b.startDate.getTime());
    const data = sortedItineraries.map((itinerary, index) => {
      const dates = getDatesInRange(itinerary.startDate, itinerary.endDate);
      const dailyWeather = dates.map((date) => {
        const cacheKey = `${itinerary.city}_${date.toISOString().split('T')[0]}`;
        const weather = weatherCache[cacheKey];
        const dateInfo = formatDate(date);

        return {
          '日期': dateInfo.fullDate,
          '星期': dateInfo.dayName,
          '天气': weather?.weather.name || '未知',
          '图标': weather?.weather.icon || '❓',
          '最低温度': weather?.lowTemp || 0,
          '最高温度': weather?.highTemp || 0,
          '降水概率': weather?.precipProb || 0,
          '预报准确率': weather?.accuracy || 0
        };
      });

      return {
        '行程编号': index + 1,
        '城市': itinerary.city,
        '开始日期': formatDate(itinerary.startDate).fullDate,
        '结束日期': formatDate(itinerary.endDate).fullDate,
        '每日天气': dailyWeather
      };
    });

    downloadFile(JSON.stringify(data, null, 2), '行程天气.json', 'application/json');
  };

  const exportToImage = async (format: 'png' | 'jpg') => {
    if (itineraries.length === 0) {
      alert('请先生成行程时间线');
      return;
    }

    if (!timelineRef.current) {
      alert('无法找到时间线元素');
      return;
    }

    setExporting(format);

    try {
      const canvas = await html2canvas(timelineRef.current, {
        scale: 2,
        useCORS: true,
        backgroundColor: '#ffffff',
        logging: false,
        allowTaint: true
      });

      const dataUrl = format === 'jpg'
        ? canvas.toDataURL('image/jpeg', 0.95)
        : canvas.toDataURL('image/png');

      const link = document.createElement('a');
      link.href = dataUrl;
      link.download = `行程天气.${format}`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);

      alert('✅ 图片导出成功！');
    } catch (error) {
      console.error('导出失败:', error);
      alert('❌ 图片导出失败，请重试');
    } finally {
      setExporting(null);
    }
  };

  const downloadFile = (content: string, filename: string, type: string) => {
    const blob = new Blob([content], { type });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
  };

  const buttons = [
    { id: 'text', label: '文本格式', icon: FileText, onClick: exportToText, color: 'bg-ios-green' },
    { id: 'json', label: 'JSON格式', icon: FileJson, onClick: exportToJSON, color: 'bg-ios-blue' },
    { id: 'png', label: 'PNG图片', icon: ImageIcon, onClick: () => exportToImage('png'), color: 'bg-ios-purple' },
    { id: 'jpg', label: 'JPG图片', icon: ImageIcon, onClick: () => exportToImage('jpg'), color: 'bg-ios-pink' },
  ];

  return (
    <div className="flex flex-wrap gap-3">
      {buttons.map((button) => (
        <button
          key={button.id}
          onClick={button.onClick}
          disabled={exporting === button.id}
          className={`flex items-center gap-2 px-5 py-3 ${button.color} text-white font-semibold rounded-ios-sm hover:opacity-90 transition-opacity disabled:opacity-50 disabled:cursor-not-allowed shadow-ios`}
        >
          {exporting === button.id ? (
            <>
              <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin-ios" />
              <span>导出中...</span>
            </>
          ) : (
            <>
              <button.icon className="w-5 h-5" />
              <span>{button.label}</span>
            </>
          )}
        </button>
      ))}
    </div>
  );
}
