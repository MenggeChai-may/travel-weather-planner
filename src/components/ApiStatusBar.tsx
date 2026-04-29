import { useState, useEffect } from 'react';
import { checkApiStatus } from '../services/api';

export default function ApiStatusBar() {
  const [status, setStatus] = useState<{ online: boolean; message: string }>({
    online: false,
    message: '天气API状态：检查中...'
  });

  useEffect(() => {
    checkApiStatus().then(setStatus);
  }, []);

  const getStatusDotClass = () => {
    if (status.message.includes('检查中')) return 'bg-ios-orange animate-pulse-ios';
    if (status.online) return 'bg-ios-green';
    return 'bg-ios-red';
  };

  return (
    <div className="fixed top-0 left-0 right-0 z-50 glass border-b border-ios-gray-200">
      <div className="max-w-[980px] mx-auto px-5 py-3 flex items-center gap-3">
        <div className={`w-2.5 h-2.5 rounded-full ${getStatusDotClass()}`} />
        <span className="text-sm font-medium text-ios-gray-900">
          {status.message}
        </span>
      </div>
    </div>
  );
}
