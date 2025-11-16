@echo off
REM ========================================
REM AI-NET-Guard Windows启动脚本
REM ========================================

echo ========================================
echo   AI-NET-Guard 启动脚本
echo   把网络交给AI，把周末留给自己
echo ========================================
echo.

REM 检查Python是否已安装
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [错误] 未检测到Python，请先安装Python 3.9+
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [信息] Python版本检查通过
echo.

REM 检查虚拟环境是否存在
if not exist "venv\Scripts\activate.bat" (
    echo [信息] 虚拟环境不存在，正在创建...
    python -m venv venv
    if %errorlevel% neq 0 (
        echo [错误] 创建虚拟环境失败
        pause
        exit /b 1
    )
    echo [信息] 虚拟环境创建成功
    echo.
)

REM 激活虚拟环境
echo [信息] 激活虚拟环境...
call venv\Scripts\activate.bat

REM 检查依赖是否已安装
if not exist "venv\Lib\site-packages\flask" (
    echo [信息] 依赖未安装，正在安装...
    pip install -r requirements.txt
    if %errorlevel% neq 0 (
        echo [错误] 依赖安装失败
        pause
        exit /b 1
    )
    echo [信息] 依赖安装成功
    echo.
)

REM 检查.env文件是否存在
if not exist ".env" (
    echo [警告] 配置文件.env不存在
    echo [信息] 正在从.env.example创建.env文件...
    copy .env.example .env >nul
    echo [警告] 请编辑.env文件，填写必要的配置（如AI API密钥）
    echo [警告] 配置文件路径: %CD%\.env
    echo.
    echo 按任意键继续启动（使用默认配置）...
    pause >nul
)

REM 创建必要的目录
if not exist "data" mkdir data
if not exist "logs" mkdir logs
if not exist "reports" mkdir reports
if not exist "config" mkdir config

REM 启动应用
echo.
echo ========================================
echo   正在启动 AI-NET-Guard...
echo ========================================
echo.
echo [信息] 访问地址: http://localhost:5000
echo [信息] 按 Ctrl+C 停止服务器
echo.

REM 启动Flask应用
python app.py

REM 如果应用意外退出
echo.
echo [信息] 应用已停止
pause