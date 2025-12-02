"""
E-R 图解析 API 端点

负责：
1. 接收 SQL 建表语句
2. 解析并生成 E-R 图数据结构
3. 返回图形节点和连接数据
4. 支持多种布局算法
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from app.services.er_parser_service import er_parser_service
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

class SQLRequest(BaseModel):
    """SQL 请求模型"""
    sql: str
    layout_algorithm: Optional[str] = "force-directed"
    optimize_layout: Optional[bool] = True

class ERResponse(BaseModel):
    """E-R 图响应模型"""
    success: bool
    message: str
    nodes: List[Dict[str, Any]]
    links: List[Dict[str, Any]]
    tables: Optional[List[Dict[str, Any]]] = None
    layout: Optional[str] = None
    errors: Optional[List[str]] = None

class LayoutRequest(BaseModel):
    """布局请求模型"""
    nodes: List[Dict[str, Any]]
    links: List[Dict[str, Any]]
    algorithm: str = "force-directed"

class ExportRequest(BaseModel):
    """导出请求模型"""
    graph_data: Dict[str, Any]
    format: str = "json"  # json, svg, png

@router.post("/parse-sql", response_model=ERResponse)
async def parse_sql_to_er(request: SQLRequest):
    """
    解析 SQL 建表语句并生成 E-R 图数据

    Args:
        request: SQL 请求对象

    Returns:
        ERResponse: E-R 图数据结构
    """
    try:
        logger.info(f"开始解析 SQL 生成 E-R 图，布局算法: {request.layout_algorithm}")

        # 使用 E-R 解析服务
        er_data = er_parser_service.parse_sql_to_er_data(request.sql)

        if not er_data['success']:
            return ERResponse(
                success=False,
                message=er_data['message'],
                nodes=[],
                links=[],
                errors=er_data['errors']
            )

        # 应用布局优化
        graph_data = {
            'nodes': er_data['nodes'],
            'links': er_data['links']
        }

        if request.optimize_layout:
            graph_data = er_parser_service.optimize_layout(graph_data)

        logger.info(f"E-R 图解析成功，节点数: {len(graph_data['nodes'])}, 连接数: {len(graph_data['links'])}")

        return ERResponse(
            success=True,
            message=er_data['message'],
            nodes=graph_data['nodes'],
            links=graph_data['links'],
            tables=er_data.get('tables'),
            layout=graph_data.get('layout'),
            errors=None
        )

    except Exception as e:
        logger.error(f"SQL 解析失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"E-R 图生成失败: {str(e)}")

@router.post("/optimize-layout")
async def optimize_graph_layout(request: LayoutRequest):
    """
    优化图形布局

    Args:
        request: 布局请求对象

    Returns:
        Dict: 优化后的布局数据
    """
    try:
        logger.info(f"开始优化布局，算法: {request.algorithm}")

        graph_data = {
            'nodes': request.nodes,
            'links': request.links
        }

        # 应用布局优化
        optimized_data = er_parser_service.optimize_layout(graph_data)

        return {
            'success': True,
            'message': '布局优化成功',
            'nodes': optimized_data['nodes'],
            'links': optimized_data['links'],
            'layout': optimized_data.get('layout')
        }

    except Exception as e:
        logger.error(f"布局优化失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"布局优化失败: {str(e)}")

@router.post("/export")
async def export_er_diagram(request: ExportRequest):
    """
    导出 E-R 图

    Args:
        request: 导出请求对象

    Returns:
        Dict: 导出结果
    """
    try:
        logger.info(f"开始导出 E-R 图，格式: {request.format}")

        if request.format == "json":
            exported_data = er_parser_service.export_as_data(request.graph_data)
            return {
                'success': True,
                'message': '导出成功',
                'data': exported_data,
                'format': 'json'
            }
        else:
            # 其他格式暂不支持
            return {
                'success': False,
                'message': f'暂不支持 {request.format} 格式导出',
                'data': None,
                'format': request.format
            }

    except Exception as e:
        logger.error(f"导出失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"导出失败: {str(e)}")

@router.get("/layout-algorithms")
async def get_layout_algorithms():
    """
    获取可用的布局算法

    Returns:
        Dict: 布局算法列表
    """
    algorithms = {
        "algorithms": [
            {
                "name": "force-directed",
                "display_name": "力导向布局",
                "description": "自动排列节点，避免重叠，适合大多数图形"
            },
            {
                "name": "hierarchical",
                "display_name": "层次布局",
                "description": "按层次排列节点，适合树状结构"
            },
            {
                "name": "circular",
                "display_name": "圆形布局",
                "description": "节点按圆形排列，适合简单图形"
            }
        ]
    }

    return {
        'success': True,
        'message': '获取布局算法成功',
        'data': algorithms
    }

@router.post("/validate-sql")
async def validate_sql_for_er(sql: str):
    """
    验证 SQL 是否适合生成 E-R 图

    Args:
        sql: SQL 语句

    Returns:
        Dict: 验证结果
    """
    try:
        validation_result = {
            'is_valid': True,
            'errors': [],
            'warnings': [],
            'suggestions': []
        }

        # 基础语法检查
        if not sql.strip():
            validation_result['errors'].append("SQL 语句不能为空")
            validation_result['is_valid'] = False
            return validation_result

        sql_upper = sql.upper()

        # 检查是否包含建表语句
        if "CREATE TABLE" not in sql_upper:
            validation_result['errors'].append("未找到 CREATE TABLE 语句")
            validation_result['is_valid'] = False

        # 检查表结构
        if "(" not in sql or ")" not in sql:
            validation_result['errors'].append("表定义格式错误，缺少括号")
            validation_result['is_valid'] = False

        # 检查分号
        if not sql.strip().endswith(";"):
            validation_result['warnings'].append("建议以分号结束 SQL 语句")

        # 提供建议
        if "PRIMARY KEY" not in sql_upper:
            validation_result['suggestions'].append("建议为主键添加 PRIMARY KEY 约束")

        if "FOREIGN KEY" not in sql_upper:
            validation_result['suggestions'].append("如需表间关联，建议添加外键约束")

        if "COMMENT" not in sql_upper:
            validation_result['suggestions'].append("建议为表和字段添加注释以生成更清晰的 E-R 图")

        return validation_result

    except Exception as e:
        logger.error(f"SQL 验证失败: {str(e)}")
        return {
            'is_valid': False,
            'errors': [f"验证过程出错: {str(e)}"],
            'warnings': [],
            'suggestions': []
        }

@router.get("/graph-statistics")
async def get_graph_statistics(nodes: List[Dict[str, Any]], links: List[Dict[str, Any]]):
    """
    获取图形统计信息

    Args:
        nodes: 节点列表
        links: 连接列表

    Returns:
        Dict: 统计信息
    """
    try:
        # 统计节点类型
        node_types = {}
        for node in nodes:
            category = node.get('category', 'Unknown')
            node_types[category] = node_types.get(category, 0) + 1

        # 统计连接类型
        link_types = {}
        for link in links:
            link_type = link.get('type', 'unknown')
            link_types[link_type] = link_types.get(link_type, 0) + 1

        # 计算图形密度
        max_links = len(nodes) * (len(nodes) - 1) / 2
        density = len(links) / max_links if max_links > 0 else 0

        statistics = {
            'total_nodes': len(nodes),
            'total_links': len(links),
            'node_types': node_types,
            'link_types': link_types,
            'graph_density': round(density, 3),
            'is_connected': len(links) >= len(nodes) - 1,
            'complexity': '简单' if len(nodes) <= 10 else '中等' if len(nodes) <= 20 else '复杂'
        }

        return {
            'success': True,
            'message': '统计信息获取成功',
            'statistics': statistics
        }

    except Exception as e:
        logger.error(f"统计信息获取失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"统计信息获取失败: {str(e)}")