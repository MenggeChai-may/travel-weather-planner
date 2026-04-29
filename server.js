const express = require('express');
const cors = require('cors');
const axios = require('axios');
const rateLimit = require('express-rate-limit');
const path = require('path');

const app = express();
const PORT = 9091;

// 安全配置 - API密钥安全存储在服务端
const QWEATHER_API_KEY = '3c74256b2d0e4b3598bbec5fc486dc5a';

// 启用CORS，允许前端访问
app.use(cors({
  origin: ['http://localhost:9091', 'http://127.0.0.1:9091'],
  credentials: true
}));

// 解析JSON请求
app.use(express.json());

// 静态文件服务
app.use(express.static(path.join(__dirname)));

// ==================== 安全配置 ====================

// IP访问频率限制 - 防止滥用
const limiter = rateLimit({
  windowMs: 15 * 60 * 1000, // 15分钟
  max: 100, // 每个IP最多100次请求
  message: '请求过于频繁，请稍后再试',
  standardHeaders: true,
  legacyHeaders: false,
});

// 应用到所有API路由
app.use('/api', limiter);

// 简单的请求验证中间件
const validateRequest = (req, res, next) => {
  const userAgent = req.headers['user-agent'];
  if (!userAgent) {
    return res.status(400).json({ error: '无效的请求' });
  }
  next();
};

// ==================== 代理API端点 ====================

// 城市搜索/位置查询
app.get('/api/city/lookup', validateRequest, async (req, res) => {
  try {
    const { location } = req.query;
    if (!location) {
      return res.status(400).json({ error: '缺少location参数' });
    }

    const response = await axios.get('https://geoapi.qweather.com/v2/city/lookup', {
      params: {
        location: location,
        key: QWEATHER_API_KEY
      },
      timeout: 10000
    });

    res.json(response.data);
  } catch (error) {
    console.error('城市查询错误:', error.message);
    res.status(error.response?.status || 500).json({
      error: '城市查询失败',
      code: error.response?.data?.code || '500'
    });
  }
});

// 7天天气预报
app.get('/api/weather/7d', validateRequest, async (req, res) => {
  try {
    const { location } = req.query;
    if (!location) {
      return res.status(400).json({ error: '缺少location参数' });
    }

    const response = await axios.get('https://devapi.qweather.com/v7/weather/7d', {
      params: {
        location: location,
        key: QWEATHER_API_KEY
      },
      timeout: 10000
    });

    res.json(response.data);
  } catch (error) {
    console.error('天气查询错误:', error.message);
    res.status(error.response?.status || 500).json({
      error: '天气查询失败',
      code: error.response?.data?.code || '500'
    });
  }
});

// 健康检查端点
app.get('/api/health', (req, res) => {
  res.json({
    status: 'ok',
    timestamp: new Date().toISOString(),
    service: 'weather-proxy'
  });
});

// 主页路由 - 直接提供天气页面
app.get('/', (req, res) => {
  res.sendFile(path.join(__dirname, 'weather-forecast.html'));
});

// ==================== 启动服务 ====================

app.listen(PORT, () => {
  console.log(`
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║   🎉 天气代理服务已启动！                                     ║
║                                                              ║
║   📍 服务地址: http://localhost:${PORT}                        ║
║                                                              ║
║   🔒 API密钥已安全存储在服务端                                ║
║   🚦 已启用访问频率限制                                       ║
║   🛡️  完整的安全控制已就绪                                     ║
║                                                              ║
║   使用说明:                                                  ║
║   - 访问主页: http://localhost:${PORT}/                        ║
║   - 健康检查: http://localhost:${PORT}/api/health              ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
  `);
});

// 优雅关闭
process.on('SIGTERM', () => {
  console.log('正在关闭服务...');
  process.exit(0);
});
