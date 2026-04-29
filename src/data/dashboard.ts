// TikTok 仪表板 Mock 数据

// GMV 统计数据
export const gmvStats = {
  totalGMV: {
    value: 22.5,
    unit: 'M',
    change: 0.50,
    changeType: 'up' as const
  },
  video: {
    value: 10.5,
    unit: 'M',
    change: 3.17,
    changeType: 'up' as const
  },
  live: {
    value: 5.2,
    unit: 'M',
    change: 11.03,
    changeType: 'up' as const
  },
  productCard: {
    value: 7.0,
    unit: 'M',
    change: 0.93,
    changeType: 'up' as const
  },
  shopTab: {
    value: 6.2,
    unit: 'M',
    change: 0.97,
    changeType: 'up' as const
  }
};

// 趋势图表数据
export const trendData = [
  { time: '00:00', value: 4.2 },
  { time: '04:00', value: 3.8 },
  { time: '08:00', value: 1.5 },
  { time: '12:00', value: 2.8 },
  { time: '16:00', value: 3.5 },
  { time: '20:00', value: 3.2 },
  { time: '24:00', value: 3.6 }
];

// 分类数据
export const categoryData = [
  {
    name: 'Collectibles, Luxury Resale &...',
    value: 2.5,
    unit: 'M',
    change: 10.28,
    icon: '💎'
  },
  {
    name: 'MNI',
    value: 1.9,
    unit: 'M',
    change: 2.25,
    icon: '📱'
  },
  {
    name: 'Fashion',
    value: 1.8,
    unit: 'M',
    change: 5.04,
    icon: '👗'
  },
  {
    name: 'Beauty, Food & Beverage',
    value: 1.7,
    unit: 'M',
    change: 1.80,
    icon: '💄'
  }
];

// 商品排行榜
export const topProducts = [
  {
    rank: 1,
    name: 'AC BREAKZ DIVISIONA...',
    gmv: 101.3,
    unit: 'K',
    price: 613.92,
    stock: '91.8K',
    cvr: 0.32,
    isNew: false,
    image: 'https://picsum.photos/id/1/100/100'
  },
  {
    rank: 2,
    name: 'ORO 14/10K',
    gmv: 53.3,
    unit: 'K',
    price: 416.47,
    stock: '172',
    cvr: null,
    isNew: true,
    image: 'https://picsum.photos/id/2/100/100'
  },
  {
    rank: 3,
    name: 'Topps Chrome Breakers ...',
    gmv: 40.1,
    unit: 'K',
    price: 574.63,
    stock: '0',
    cvr: null,
    isNew: true,
    image: 'https://picsum.photos/id/3/100/100'
  },
  {
    rank: 4,
    name: "[Mother's Day Gift] M...",
    gmv: 40.0,
    unit: 'K',
    price: 163.22,
    stock: '4.5K',
    cvr: 0.93,
    isNew: false,
    image: 'https://picsum.photos/id/119/100/100'
  },
  {
    rank: 5,
    name: '2025-26 Topps Cosmic ...',
    gmv: 40.0,
    unit: 'K',
    price: 2.5,
    stock: '0',
    cvr: null,
    isNew: true,
    image: 'https://picsum.photos/id/6/100/100'
  },
  {
    rank: 6,
    name: 'Tuesday Night 4/28 D...',
    gmv: 22.9,
    unit: 'K',
    price: 22.9,
    stock: '14',
    cvr: null,
    isNew: false,
    image: 'https://picsum.photos/id/8/100/100'
  },
  {
    rank: 7,
    name: 'Toplux Magnesium Com...',
    gmv: 22.6,
    unit: 'K',
    price: 12.7,
    stock: '121.6K',
    cvr: 0.33,
    isNew: false,
    image: 'https://picsum.photos/id/9/100/100'
  }
];

// 标签页数据
export const tabs = [
  { key: 'all', label: 'All' },
  { key: 'local', label: 'Local' },
  { key: 'gspop', label: 'GS POP' },
  { key: 'gsfull', label: 'GS Full Service' },
  { key: 'industry', label: 'All Industry' }
];

// 子标签页
export const subTabs = [
  { key: 'live', label: 'Top LIVE' },
  { key: 'video', label: 'Top Video' },
  { key: 'creator', label: 'Top Creator' }
];

// 筛选选项
export const filterOptions = {
  timeRange: ['Today', 'Yesterday', 'Last 7 Days', 'Last 30 Days'],
  region: ['US', 'UK', 'CA', 'AU'],
  customized: ['Customized', 'Standard']
};
