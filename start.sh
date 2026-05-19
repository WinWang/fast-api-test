#!/bin/zsh
set -e

cd "$(dirname "$0")"

echo "=== 检查 Python 环境 ==="
if command -v python3 &> /dev/null; then
    PYTHON=python3
elif command -v python &> /dev/null; then
    PYTHON=python
else
    echo "错误：找不到 python3 或 python 命令"
    exit 1
fi

echo "使用 Python: $($PYTHON --version)"

echo ""
echo "=== 创建虚拟环境 ==="
if [ ! -f ".venv/bin/activate" ]; then
    $PYTHON -m venv .venv
    echo "虚拟环境已创建"
else
    echo "虚拟环境已存在"
fi

echo ""
echo "=== 激活虚拟环境并升级 pip ==="
source .venv/bin/activate
pip install --upgrade pip setuptools

echo ""
echo "=== 安装项目依赖 ==="
pip install -e .

echo ""
echo "=== 启动 FastAPI 服务 ==="
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
