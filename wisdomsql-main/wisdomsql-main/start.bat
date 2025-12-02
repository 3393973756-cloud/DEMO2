@echo off
echo 🧠 WisdomSQL - 智能数据库设计助手
echo =====================================

echo.
echo 📦 检查 Python 环境...
python --version >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo ❌ Python 未安装或不在 PATH 中
    echo 请先安装 Python 3.8 或更高版本
    pause
    exit /b 1
)

echo ✅ Python 环境检查通过

echo.
echo 📦 检查后端依赖...
cd backend

REM 检查是否存在 requirements.txt
if not exist requirements.txt (
    echo ❌ requirements.txt 文件不存在
    pause
    exit /b 1
)

REM 尝试导入测试
python -c "import fastapi" >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo ⚠️  检测到依赖可能未安装，正在安装...
    pip install -r requirements.txt
    if %ERRORLEVEL% NEQ 0 (
        echo ❌ 依赖安装失败
        echo 请尝试运行 install.bat 手动安装
        pause
        exit /b 1
    )
)

echo ✅ 后端依赖检查通过

echo.
echo 🚀 启动后端服务...
echo 后端将在 http://localhost:8000 启动
echo API 文档: http://localhost:8000/docs
echo.
start cmd /k "echo 🚀 后端服务运行中... & python main.py"

echo.
echo 📦 检查前端依赖...
cd ../frontend

REM 检查是否安装了 Node.js
npm --version >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo ❌ Node.js 未安装或不在 PATH 中
    echo 请先安装 Node.js 16 或更高版本
    pause
    exit /b 1
)

REM 检查是否安装了依赖
if not exist node_modules (
    echo ⚠️  正在安装前端依赖...
    npm install
    if %ERRORLEVEL% NEQ 0 (
        echo ❌ 前端依赖安装失败
        pause
        exit /b 1
    )
)

echo ✅ 前端依赖检查通过

echo.
echo 🚀 启动前端服务...
echo 前端将在 http://localhost:3000 启动
echo.
start cmd /k "echo 🎨 前端服务运行中... & npm run dev"

echo.
echo ✅ 服务启动完成！
echo 📱 前端地址: http://localhost:3000
echo 🔗 后端API: http://localhost:8000
echo 📖 API文档: http://localhost:8000/docs
echo.
echo 请等待几秒钟让服务完全启动...
echo =====================================
echo 如果遇到问题，请运行:
echo   - install.bat  (重新安装依赖)
echo   - quick_start.bat  (测试环境)
pause