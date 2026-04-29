#!/bin/bash
# 启动天气API后端服务

echo "🌤️ 启动天气API后端服务..."

# 检查Python是否安装
if ! command -v python3 &> /dev/null; then
    echo "❌ 错误：未找到Python3，请先安装Python"
    exit 1
fi

# 检查Flask是否安装
if ! python3 -c "import flask" &> /dev/null; then
    echo "📦 安装依赖..."
    pip3 install flask flask-cors requests
fi

# 启动服务
echo "🚀 启动Flask服务器..."
cd "$(dirname "$0")"
python3 app.py