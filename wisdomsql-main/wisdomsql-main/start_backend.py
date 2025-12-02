#!/usr/bin/env python3
"""
启动WisdomSQL后端服务
"""

import uvicorn
import os
import sys

def start_server():
    """启动FastAPI服务器"""

    # 添加当前目录到Python路径
    current_dir = os.path.dirname(os.path.abspath(__file__))
    backend_dir = os.path.join(current_dir, "backend")

    if backend_dir not in sys.path:
        sys.path.insert(0, backend_dir)

    print("🚀 启动WisdomSQL后端服务...")
    print(f"📁 工作目录: {backend_dir}")
    print("🌐 服务地址: http://localhost:8001")
    print("📖 API文档: http://localhost:8001/docs")
    print("⏹️  按 Ctrl+C 停止服务")
    print("-" * 50)

    try:
        # 启动服务器
        uvicorn.run(
            "main:app",
            host="0.0.0.0",
            port=8001,
            reload=True,
            log_level="info"
        )
    except KeyboardInterrupt:
        print("\n👋 服务已停止")
    except Exception as e:
        print(f"❌ 启动失败: {e}")

if __name__ == "__main__":
    start_server()