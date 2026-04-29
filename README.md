# 🌤️ 旅行天气规划器

一款清新简约的 iOS 风格旅行天气规划工具，帮助您轻松规划旅程并掌握目的地天气。

## ✨ 功能特性

- 🌍 **多城市行程规划** - 支持添加多个城市的行程
- 📅 **日期范围选择** - 灵活选择出行日期（支持未来30天）
- 🌤️ **实时天气数据** - 使用可靠的 Open-Meteo 免费天气API
- 📊 **可视化时间线** - 横向滚动展示所有行程天气
- 💾 **多种导出格式** - 支持文本、JSON、PNG、JPG 导出
- 📱 **iOS 清新风格** - 简约现代的界面设计
- ⚡ **快速响应** - 数据缓存和并行加载优化

## 🚀 快速开始

### 环境要求

- Node.js 18+ 
- Python 3.8+
- npm 或 yarn

### 安装依赖

```bash
# 安装前端依赖
npm install

# 安装后端依赖（Flask）
pip install flask flask-cors requests
```

### 启动服务

#### 方式一：使用启动脚本（推荐）

```bash
chmod +x start-dev.sh
./start-dev.sh
```

#### 方式二：分别启动

```bash
# 终端1：启动后端API
cd backend
python3 app_openmeteo.py

# 终端2：启动前端开发服务器
npm run dev
```

### 访问应用

- 前端页面：http://localhost:5173
- 后端API：http://localhost:5000

## 📖 使用指南

### 1. 添加行程
- 在表单中输入城市名称（支持搜索）
- 点击热门城市标签快速选择
- 选择开始日期和结束日期
- 可添加多个行程形成完整旅程

### 2. 生成时间线
- 点击"生成行程时间线"按钮
- 系统自动获取所有日期的天气数据
- 显示加载进度

### 3. 查看天气
- 横向滚动查看所有行程
- 每个城市显示日期范围内的每日天气
- 包含天气图标、温度范围、降水概率

### 4. 导出数据
- **文本格式**：纯文本行程天气报告
- **JSON格式**：结构化数据，方便二次处理
- **PNG/JPG图片**：将时间线导出为图片分享

## 🏗️ 技术架构

### 前端
- **框架**：React 18 + TypeScript
- **构建工具**：Vite
- **样式**：TailwindCSS
- **图标**：Lucide React
- **日期选择**：Flatpickr
- **图片导出**：html2canvas

### 后端
- **框架**：Flask (Python)
- **天气API**：Open-Meteo（免费，无需API Key）
- **跨域支持**：Flask-CORS

### 数据流
```
用户浏览器 → React前端 → Flask后端 → Open-Meteo API
                ↓              ↓
           天气缓存      真实/模拟数据
```

## 🎨 设计规范

### 颜色系统
- 主色调：`#007aff` (iOS Blue)
- 背景渐变：`#f2f2f7` → `#e5e5ea`
- 卡片背景：`#ffffff`
- 文字主色：`#1c1c1e`
- 文字次要：`#8e8e93`

### 圆角规范
- 大卡片：16px
- 按钮/输入框：10px
- 标签：全圆角

### 阴影
- 卡片阴影：`0 2px 10px rgba(0,0,0,0.05)`
- 悬浮阴影：`0 4px 20px rgba(0,0,0,0.1)`

## 🔧 开发说明

### 项目结构
```
├── src/
│   ├── components/      # React组件
│   ├── services/        # API服务
│   ├── utils/           # 工具函数
│   ├── constants/       # 常量定义
│   ├── types/           # TypeScript类型
│   ├── App.tsx          # 主应用组件
│   ├── main.tsx         # 入口文件
│   └── index.css        # 全局样式
├── backend/
│   └── app_openmeteo.py # Flask后端API
├── .trae/documents/     # 产品文档
├── package.json
├── tsconfig.json
├── vite.config.ts
└── tailwind.config.js
```

### API 接口

#### 获取7天天气预报
```
GET /api/weather/7d?location={城市名}
```

#### 城市查询
```
GET /api/city/lookup?location={关键词}
```

#### 服务状态检查
```
GET /api/status
```

## 📝 更新日志

### v1.0.0 (2026-04-29)
- ✨ 初始版本发布
- 🌍 支持多城市行程规划
- 🌤️ 集成 Open-Meteo 天气API
- 📊 可视化时间线展示
- 💾 支持多种格式导出

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License

---

Made with ❤️ for travelers
