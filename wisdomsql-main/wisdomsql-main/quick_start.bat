@echo off
echo 🧠 WisdomSQL - 快速启动
echo ========================

echo.
echo 1. 测试 Python 环境...
python --version
if %ERRORLEVEL% NEQ 0 (
    echo ❌ Python 未安装或不在 PATH 中
    pause
    exit /b 1
)

echo.
echo 2. 进入后端目录...
cd backend

echo.
echo 3. 测试依赖安装...
python test_dependencies.py
if %ERRORLEVEL% NEQ 0 (
    echo ❌ 依赖测试失败，请先运行 install.bat
    pause
    exit /b 1
)

echo.
echo 4. 启动后端服务...
echo 🚀 后端服务启动中...
python main.py

pause