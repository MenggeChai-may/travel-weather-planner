import type { LoadingProgress as LoadingProgressType } from '../types';

interface LoadingProgressProps {
  progress: LoadingProgressType;
}

export default function LoadingProgress({ progress }: LoadingProgressProps) {
  const percentage = progress.total > 0 
    ? Math.round((progress.completed / progress.total) * 100) 
    : 0;

  return (
    <div className="text-center py-12">
      <div className="w-12 h-12 border-4 border-ios-gray-200 border-t-ios-blue rounded-full animate-spin-ios mx-auto mb-4" />
      <p className="text-ios-gray-600 mb-4">正在加载天气数据...</p>
      
      <div className="w-64 h-2 bg-ios-gray-200 rounded-full mx-auto overflow-hidden mb-3">
        <div 
          className="h-full bg-gradient-to-r from-ios-blue to-ios-teal rounded-full transition-all duration-300"
          style={{ width: `${percentage}%` }}
        />
      </div>
      
      <p className="text-sm text-ios-gray-500">
        已加载 {progress.completed}/{progress.total}
        {progress.failed > 0 && ` (${progress.failed}个使用模拟数据)`}
      </p>
    </div>
  );
}
