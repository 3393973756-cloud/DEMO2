@echo off
echo 🧠 WisdomSQL - 智能数据库设计助手
echo =====================================
echo 正在安装依赖包...

echo.
echo 📦 安装后端依赖...
cd backend

echo 创建虚拟环境...
python -m venv venv
call venv\Scripts\activate

echo 升级 pip...
python -m pip install --upgrade pip

echo 安装核心依赖...
pip install fastapi==0.104.1
pip install uvicorn[standard]==0.24.0
pip install python-multipart==0.0.6
pip install jinja2==3.1.2
pip install sqlalchemy==2.0.23
pip install pymysql==1.1.0
pip install pydantic==2.5.0
pip install pydantic-settings==2.1.0
pip install python-dotenv==1.0.0
pip install httpx==0.25.2
pip install aiofiles==23.2.1
pip install regex==2023.10.3

echo.
echo ✅ 后端依赖安装完成！

echo.
echo 📦 安装前端依赖...
cd ../frontend

call npm install

echo.
echo ✅ 前端依赖安装完成！

echo.
echo 🎉 安装完成！现在可以运行 start.bat 启动项目
echo =====================================
pause