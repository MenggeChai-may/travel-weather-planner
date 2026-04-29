#!/bin/bash

echo "=========================================="
echo "🌤️ 旅行天气规划器 - 开发环境启动"
echo "=========================================="
echo ""

# 检查 Python 后端
echo "📡 启动后端API服务..."
cd backend
python3 app_openmeteo.py &
BACKEND_PID=$!
cd ..

echo "✅ 后端服务已启动 (PID: $BACKEND_PID)"
echo ""

# 等待后端启动
sleep 2

# 检查 Node.js 前端
echo "🚀 启动前端开发服务器..."
if command -v npm &> /dev/null; then
    npm run dev &
    FRONTEND_PID=$!
    echo "✅ 前端服务已启动 (PID: $FRONTEND_PID)"
else
    echo "⚠️ npm 未找到，请手动运行前端服务"
fi

echo ""
echo "=========================================="
echo "🎉 所有服务已启动!"
echo "📱 前端地址: http://localhost:5173"
echo "🔌 后端地址: http://localhost:5001"
echo "=========================================="
echo ""
echo "按 Ctrl+C 停止所有服务"

# 捕获退出信号
trap "echo ''; echo '🛑 正在停止服务...'; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit" INT

# 保持脚本运行
wait
