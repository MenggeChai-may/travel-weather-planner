export function formatDate(date: Date): { dayName: string; fullDate: string; dateKey: string } {
  const days = ['周日', '周一', '周二', '周三', '周四', '周五', '周六'];
  const month = date.getMonth() + 1;
  const day = date.getDate();
  const dayName = days[date.getDay()];
  return {
    dayName,
    fullDate: `${month}月${day}日`,
    dateKey: date.toDateString()
  };
}

export function formatDateRange(startDate: Date, endDate: Date): string {
  const start = formatDate(startDate);
  const end = formatDate(endDate);
  return `${start.fullDate} - ${end.fullDate}`;
}

export function getDatesInRange(startDate: Date, endDate: Date): Date[] {
  const dates: Date[] = [];
  const currentDate = new Date(startDate);
  while (currentDate <= endDate) {
    dates.push(new Date(currentDate));
    currentDate.setDate(currentDate.getDate() + 1);
  }
  return dates;
}

export function getDateRange(): { today: Date; maxDate: Date } {
  const today = new Date();
  const maxDate = new Date(today);
  maxDate.setDate(today.getDate() + 30);
  return { today, maxDate };
}

export function getCacheKey(cityName: string, date: Date): string {
  const dateKey = date.toISOString().split('T')[0];
  return `${cityName}_${dateKey}`;
}
