# WisdomSQL 启动脚本 (PowerShell)

Write-Host "🧠 WisdomSQL - 智能数据库设计助手" -ForegroundColor Cyan
Write-Host "====================================" -ForegroundColor Cyan

Write-Host ""
Write-Host "📦 检查 Python 环境..." -ForegroundColor Yellow

try {
    $pythonVersion = python --version 2>&1
    Write-Host "✅ Python 环境检查通过: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Python 未安装或不在 PATH 中" -ForegroundColor Red
    Write-Host "请先安装 Python 3.8 或更高版本" -ForegroundColor Yellow
    Read-Host "按任意键退出"
    exit 1
}

Write-Host ""
Write-Host "📦 检查后端依赖..." -ForegroundColor Yellow

Set-Location backend

# 检查 requirements.txt
if (-not (Test-Path "requirements.txt")) {
    Write-Host "❌ requirements.txt 文件不存在" -ForegroundColor Red
    Read-Host "按任意键退出"
    exit 1
}

# 测试依赖导入
try {
    python -c "import fastapi" 2>$null
    Write-Host "✅ 后端依赖检查通过" -ForegroundColor Green
} catch {
    Write-Host "⚠️ 检测到依赖可能未安装，正在安装..." -ForegroundColor Yellow
    pip install -r requirements.txt
    if ($LASTEXITCODE -ne 0) {
        Write-Host "❌ 依赖安装失败" -ForegroundColor Red
        Write-Host "请手动运行: pip install -r requirements.txt" -ForegroundColor Yellow
        Read-Host "按任意键退出"
        exit 1
    }
}

Write-Host ""
Write-Host "🚀 启动后端服务..." -ForegroundColor Green
Write-Host "后端将在 http://localhost:8000 启动" -ForegroundColor Cyan
Write-Host "API 文档: http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host ""

# 启动后端
Start-Process cmd -ArgumentList "/k", "echo 🚀 后端服务运行中... & python main.py"

Write-Host ""
Write-Host "📦 检查前端依赖..." -ForegroundColor Yellow

Set-Location ../frontend

# 检查 Node.js
try {
    $nodeVersion = npm --version 2>$null
    Write-Host "✅ Node.js 环境检查通过: npm $nodeVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Node.js 未安装或不在 PATH 中" -ForegroundColor Red
    Write-Host "请先安装 Node.js 16 或更高版本" -ForegroundColor Yellow
    Read-Host "按任意键退出"
    exit 1
}

# 检查前端依赖
if (-not (Test-Path "node_modules")) {
    Write-Host "⚠️ 正在安装前端依赖..." -ForegroundColor Yellow
    npm install
    if ($LASTEXITCODE -ne 0) {
        Write-Host "❌ 前端依赖安装失败" -ForegroundColor Red
        Read-Host "按任意键退出"
        exit 1
    }
}

Write-Host "✅ 前端依赖检查通过" -ForegroundColor Green

Write-Host ""
Write-Host "🚀 启动前端服务..." -ForegroundColor Green
Write-Host "前端将在 http://localhost:3000 启动" -ForegroundColor Cyan
Write-Host ""

# 启动前端
Start-Process cmd -ArgumentList "/k", "echo 🎨 前端服务运行中... & npm run dev"

Write-Host ""
Write-Host "✅ 服务启动完成！" -ForegroundColor Green
Write-Host "📱 前端地址: http://localhost:3000" -ForegroundColor Cyan
Write-Host "🔗 后端API: http://localhost:8000" -ForegroundColor Cyan
Write-Host "📖 API文档: http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host ""
Write-Host "请等待几秒钟让服务完全启动..." -ForegroundColor Yellow
Write-Host "====================================" -ForegroundColor Cyan

Read-Host "按任意键继续"