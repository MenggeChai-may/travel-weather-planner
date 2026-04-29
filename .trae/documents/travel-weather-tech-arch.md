# 旅行天气规划器 - 技术架构文档

## 1. 架构设计

```mermaid
graph TD
    A[用户浏览器] --> B[React前端应用]
    B --> C[Flask后端API]
    C --> D[Open-Meteo天气API]
    
    subgraph "前端层"
        B
    end
    
    subgraph "后端层"
        C
    end
    
    subgraph "外部服务"
        D
    end
```

## 2. 技术描述

- **前端**：React@18 + TailwindCSS@3 + Vite
- **初始化工具**：vite-init
- **后端**：Flask@2 (Python)
- **天气API**：Open-Meteo (免费，无需API Key)
- **日期组件**：flatpickr
- **图片导出**：html2canvas

## 3. 路由定义

| 路由 | 用途 |
|------|------|
| / | 首页，行程规划和天气展示 |

**说明**：本应用为单页面应用(SPA)，所有功能在一个页面内完成。

## 4. API定义

### 4.1 核心API

#### 获取7天天气预报
```
GET /api/weather/7d?location={city_name}
```

请求参数：
| 参数名 | 参数类型 | 是否必填 | 描述 |
|--------|----------|----------|------|
| location | string | 是 | 城市名称 |

响应：
| 参数名 | 参数类型 | 描述 |
|--------|----------|------|
| code | string | 状态码，200表示成功 |
| message | string | 状态信息 |
| daily | array | 7天天气数据数组 |
| data_source | string | 数据来源 |

示例响应：
```json
{
  "code": "200",
  "message": "success",
  "daily": [
    {
      "date": "2026-04-28",
      "tempMax": "22",
      "tempMin": "12",
      "iconDay": "100",
      "pop": "20"
    }
  ],
  "data_source": "openmeteo_api"
}
```

#### 城市查询
```
GET /api/city/lookup?location={city_name}
```

请求参数：
| 参数名 | 参数类型 | 是否必填 | 描述 |
|--------|----------|----------|------|
| location | string | 是 | 搜索关键词 |

响应：
| 参数名 | 参数类型 | 描述 |
|--------|----------|------|
| code | string | 状态码 |
| location | array | 匹配的城市列表 |

#### 服务状态检查
```
GET /api/status
```

响应：
| 参数名 | 参数类型 | 描述 |
|--------|----------|------|
| status | string | 服务状态 |
| api_provider | string | API提供商 |
| data_source | string | 数据来源 |

## 5. 数据模型

### 5.1 前端数据结构

```typescript
// 行程定义
interface Itinerary {
  id: number;
  city: string;
  startDate: Date;
  endDate: Date;
  color: string;
}

// 天气数据定义
interface WeatherData {
  weather: {
    icon: string;
    name: string;
    accuracy: number;
  };
  highTemp: number;
  lowTemp: number;
  accuracy: number;
  precipProb: number;
}

// 天气缓存
interface WeatherCache {
  [key: string]: WeatherData;  // key格式: "城市名_YYYY-MM-DD"
}

// 加载进度
interface LoadingProgress {
  total: number;
  completed: number;
  failed: number;
}
```

### 5.2 后端数据结构

```python
# 城市坐标映射
CITY_COORDINATES = {
    "北京": (39.9042, 116.4074),
    "上海": (31.2304, 121.4737),
    # ...
}

# Open-Meteo天气代码映射
WEATHER_CODE_MAP = {
    0: "100",    # 晴
    1: "101",    # 多云
    # ...
}
```

## 6. 关键功能实现

### 6.1 天气数据获取流程

1. 前端请求 `/api/weather/7d?location=城市名`
2. 后端查找城市坐标
3. 调用 Open-Meteo API: `https://api.open-meteo.com/v1/forecast`
4. 转换天气代码为本地格式
5. 返回格式化数据给前端
6. 前端缓存数据避免重复请求

### 6.2 图片导出流程

1. 用户点击导出图片按钮
2. 克隆时间线DOM元素
3. 使用 html2canvas 渲染为 Canvas
4. 转换为 PNG/JPG DataURL
5. 触发下载

### 6.3 错误处理策略

- API超时：5秒超时，自动降级到模拟数据
- API不可用：使用高质量模拟数据生成
- 未知城市：返回默认天气数据

## 7. 性能优化

- **数据缓存**：前端使用内存缓存天气数据
- **并行请求**：同时获取多个日期的天气数据
- **超时控制**：所有API请求设置超时时间
- **懒加载**：时间线按需渲染

## 8. 部署说明

### 后端部署
```bash
cd backend
pip install flask flask-cors requests
python app_openmeteo.py
```

### 前端部署
```bash
npm install
npm run build
# 部署dist目录到静态服务器
```

**注意**：开发阶段前端通过代理或直接请求 localhost:5000 访问后端API。
