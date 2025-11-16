#!/bin/bash
# ========================================
# AI-NET-Guard Linux/macOS启动脚本
# ========================================

echo "========================================"
echo "  AI-NET-Guard 启动脚本"
echo "  把网络交给AI，把周末留给自己"
echo "========================================"
echo ""

# 检查Python是否已安装
if ! command -v python3 &> /dev/null; then
    echo "[错误] 未检测到Python3，请先安装Python 3.9+"
    echo "安装方法:"
    echo "  Ubuntu/Debian: sudo apt-get install python3 python3-venv python3-pip"
    echo "  CentOS/RHEL: sudo yum install python3 python3-pip"
    echo "  macOS: brew install python3"
    exit 1
fi

echo "[信息] Python版本检查通过"
echo ""

# 检查虚拟环境是否存在
if [ ! -d "venv" ]; then
    echo "[信息] 虚拟环境不存在，正在创建..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "[错误] 创建虚拟环境失败"
        exit 1
    fi
    echo "[信息] 虚拟环境创建成功"
    echo ""
fi

# 激活虚拟环境
echo "[信息] 激活虚拟环境..."
source venv/bin/activate

# 检查依赖是否已安装
if [ ! -f "venv/lib/python*/site-packages/flask/__init__.py" ]; then
    echo "[信息] 依赖未安装，正在安装..."
    pip install -r requirements.txt
    if [ $? -ne 0 ]; then
        echo "[错误] 依赖安装失败"
        exit 1
    fi
    echo "[信息] 依赖安装成功"
    echo ""
fi

# 检查.env文件是否存在
if [ ! -f ".env" ]; then
    echo "[警告] 配置文件.env不存在"
    echo "[信息] 正在从.env.example创建.env文件..."
    cp .env.example .env
    echo "[警告] 请编辑.env文件，填写必要的配置（如AI API密钥）"
    echo "[警告] 配置文件路径: $(pwd)/.env"
    echo ""
    echo "按回车键继续启动（使用默认配置）..."
    read
fi

# 创建必要的目录
mkdir -p data logs reports config

# 启动应用
echo ""
echo "========================================"
echo "  正在启动 AI-NET-Guard..."
echo "========================================"
echo ""
echo "[信息] 访问地址: http://localhost:5000"
echo "[信息] 按 Ctrl+C 停止服务器"
echo ""

# 启动Flask应用
python app.py

# 如果应用意外退出
echo ""
echo "[信息] 应用已停止"