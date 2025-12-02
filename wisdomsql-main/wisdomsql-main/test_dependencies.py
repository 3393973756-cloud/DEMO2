#!/usr/bin/env python3
"""
测试依赖包是否正确安装
"""

def test_imports():
    """测试所有必要的导入"""
    print("🧪 测试依赖包导入...")

    try:
        # FastAPI & Web
        import fastapi
        import uvicorn
        import jinja2
        print("✅ FastAPI & Web 包导入成功")
    except ImportError as e:
        print(f"❌ FastAPI & Web 包导入失败: {e}")
        return False

    try:
        # Database & ORM
        import sqlalchemy
        import pymysql
        print("✅ 数据库包导入成功")
    except ImportError as e:
        print(f"❌ 数据库包导入失败: {e}")
        return False

    try:
        # Data Processing
        import pydantic
        import pydantic_settings
        import python_dotenv
        print("✅ 数据处理包导入成功")
    except ImportError as e:
        print(f"❌ 数据处理包导入失败: {e}")
        return False

    try:
        # Utilities
        import httpx
        import aiofiles
        import regex
        print("✅ 工具包导入成功")
    except ImportError as e:
        print(f"❌ 工具包导入失败: {e}")
        return False

    # 测试本地模块
    try:
        from app.core.config import settings
        from app.models.schemas import UserRequest
        from app.agents.requirement_analyzer import requirement_analyzer
        print("✅ 本地模块导入成功")
    except ImportError as e:
        print(f"❌ 本地模块导入失败: {e}")
        return False

    print("\n🎉 所有依赖包测试通过！")
    return True

def test_basic_functionality():
    """测试基本功能"""
    print("\n🧪 测试基本功能...")

    try:
        from app.models.schemas import UserRequest, RequestType

        # 创建测试请求
        test_request = UserRequest(
            request_type=RequestType.CREATE_DATABASE,
            user_input="我需要设计一个电商系统，包含用户、商品、订单管理"
        )

        print("✅ 数据模型创建成功")

        # 测试需求分析器
        import asyncio

        async def test_analyzer():
            from app.agents.requirement_analyzer import requirement_analyzer

            result = await requirement_analyzer.analyze_requirement(test_request)

            print(f"✅ 需求分析成功，识别到 {len(result.entities)} 个实体")
            print(f"   - 实体: {[e.name for e in result.entities]}")
            print(f"   - 关系: {len(result.relationships)} 个")

            return True

        # 运行异步测试
        result = asyncio.run(test_analyzer())
        return result

    except Exception as e:
        print(f"❌ 基本功能测试失败: {e}")
        return False

if __name__ == "__main__":
    print("🧠 WisdomSQL 依赖测试")
    print("=" * 50)

    # 测试导入
    import_success = test_imports()

    if import_success:
        # 测试功能
        function_success = test_basic_functionality()

        if function_success:
            print("\n🎉 所有测试通过！可以启动应用了。")
            print("\n启动命令:")
            print("  python main.py")
        else:
            print("\n❌ 功能测试失败，请检查代码")
    else:
        print("\n❌ 依赖测试失败，请重新安装依赖")
        print("\n安装命令:")
        print("  pip install -r requirements.txt")
        print("  或者运行 install.bat")