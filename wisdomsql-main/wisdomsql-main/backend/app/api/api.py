from fastapi import APIRouter

from app.api.endpoints import (
    projects,
    analysis,
    er_model,
    sql_generator,
    sql_generator_unified,
    python_generator,
    chat,
    ai_assistant,
    simple_ai,
    er_parser,
    system
)

api_router = APIRouter()

# 注册各个模块的路由
api_router.include_router(
    projects.router,
    prefix="/projects",
    tags=["projects"]
)

api_router.include_router(
    analysis.router,
    prefix="/analysis",
    tags=["analysis"]
)

api_router.include_router(
    er_model.router,
    prefix="/er-model",
    tags=["er-model"]
)

api_router.include_router(
    sql_generator_unified.router,
    prefix="/sql",
    tags=["sql"]
)

api_router.include_router(
    python_generator.router,
    prefix="/python",
    tags=["python"]
)

api_router.include_router(
    chat.router,
    prefix="/chat",
    tags=["chat"]
)

api_router.include_router(
    simple_ai.router,
    prefix="/ai-assistant",
    tags=["simple_ai"]
)

api_router.include_router(
    er_parser.router,
    prefix="/er-parser",
    tags=["er-parser"]
)

api_router.include_router(
    system.router,
    prefix="/system",
    tags=["system"]
)