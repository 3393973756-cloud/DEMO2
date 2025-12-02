"""
E-R 图解析服务

负责：
1. SQL 建表语句解析
2. 生成 E-R 图数据结构
3. 数据可视化转换
"""

from typing import List, Dict, Any
from app.services.sql_parser_service import sql_parser_service
import logging

logger = logging.getLogger(__name__)


class ERParserService:
    """E-R 图解析服务"""

    def __init__(self):
        self.sql_parser = sql_parser_service

    def parse_sql_to_er_data(self, sql: str) -> Dict[str, Any]:
        """
        解析 SQL 并生成 E-R 图数据

        Args:
            sql: SQL 建表语句

        Returns:
            Dict: E-R 图数据结构
        """
        try:
            logger.info("开始从 SQL 生成 E-R 图数据")

            # 解析 SQL
            er_model_data = self.sql_parser.parse_to_er_model(sql)

            if not er_model_data['success']:
                return {
                    'success': False,
                    'errors': er_model_data['errors'],
                    'message': 'SQL 解析失败',
                    'nodes': [],
                    'links': []
                }

            # 转换为图节点数据结构
            graph_data = self._convert_to_graph_data(er_model_data)

            logger.info(f"E-R 图数据生成成功，节点数: {len(graph_data['nodes'])}, 连接数: {len(graph_data['links'])}")

            return {
                'success': True,
                'message': 'E-R 图生成成功',
                'nodes': graph_data['nodes'],
                'links': graph_data['links'],
                'tables': er_model_data.get('tables', [])
            }

        except Exception as e:
            logger.error(f"E-R 图生成失败: {str(e)}")
            return {
                'success': False,
                'errors': [str(e)],
                'message': 'E-R 图生成失败',
                'nodes': [],
                'links': []
            }

    def _convert_to_graph_data(self, er_model_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        将 E-R 模型数据转换为图数据结构

        Args:
            er_model_data: E-R 模型数据

        Returns:
            Dict: 图数据结构（nodes 和 links）
        """
        nodes = []
        links = []

        # 收集外键关系
        foreign_key_relations = {}

        # 生成节点和连接数据
        for entity in er_model_data['entities']:
            # 添加实体节点
            nodes.append({
                'id': entity['name'],
                'category': 'Entity',
                'name': entity['description'] or entity['name'],
                'x': 0,  # 将由布局算法计算
                'y': 0,
                'color': '#1890ff',
                'shape': 'rectangle'
            })

            # 添加属性节点
            for attr in entity['attributes']:
                if attr['name'] in ['id', 'created_at', 'updated_at']:
                    continue  # 跳过基础列

                attr_node_id = f"{entity['name']}_{attr['name']}"
                nodes.append({
                    'id': attr_node_id,
                    'category': 'Attribute',
                    'name': attr['description'] or attr['name'],
                    'x': 0,
                    'y': 0,
                    'isPrimaryKey': attr['primary_key'],
                    'color': '#1890ff' if not attr['primary_key'] else '#f50',
                    'shape': 'ellipse'
                })

                # 属性与实体的连接
                links.append({
                    'source': entity['name'],
                    'target': attr_node_id,
                    'type': 'attribute',
                    'label': ''
                })

        # 处理关系
        processed_relations = set()
        for relationship in er_model_data['relationships']:
            source = relationship['source_entity']
            target = relationship['target_entity']
            relation_key = f"{source}-{target}"

            if relation_key in processed_relations:
                continue  # 避免重复关系

            # 添加关系节点
            relationship_id = f"{source}-{target}-relationship"
            nodes.append({
                'id': relationship_id,
                'category': 'Relationship',
                'name': relationship['description'] or '关联',
                'x': 0,
                'y': 0,
                'color': '#1890ff',
                'shape': 'diamond'
            })

            # 添加关系连接
            links.append({
                'source': source,
                'target': relationship_id,
                'type': 'relationship',
                'label': self._get_relationship_label(relationship['relationship_type'], 'source')
            })

            links.append({
                'source': relationship_id,
                'target': target,
                'type': 'relationship',
                'label': self._get_relationship_label(relationship['relationship_type'], 'target')
            })

            processed_relations.add(relation_key)

        return {
            'nodes': nodes,
            'links': links
        }

    def _get_relationship_label(self, relationship_type: str, direction: str) -> str:
        """获取关系标签"""
        labels = {
            'one-to-one': {
                'source': '1',
                'target': '1'
            },
            'one-to-many': {
                'source': '1',
                'target': 'N'
            },
            'many-to-many': {
                'source': 'N',
                'target': 'N'
            }
        }

        return labels.get(relationship_type, {}).get(direction, '')

    def optimize_layout(self, graph_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        优化图布局

        Args:
            graph_data: 图数据

        Returns:
            Dict: 优化后的图数据
        """
        # 简单的布局算法
        return {
            **graph_data,
            'layout': 'force-directed',
            'nodes': self._apply_force_layout(graph_data['nodes'])
        }

    def _apply_force_layout(self, nodes: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """应用力导向布局"""
        # 这里可以实现简单的力导向算法
        # 为了简化，我们使用固定布局
        positions = {}

        entity_nodes = [node for node in nodes if node['category'] == 'Entity']
        attribute_nodes = [node for node in nodes if node['category'] == 'Attribute']
        relationship_nodes = [node for node in nodes if node['category'] == 'Relationship']

        # 实体节点布局（圆形排列）
        radius = 200
        for i, node in enumerate(entity_nodes):
            angle = (2 * 3.14159 * i) / len(entity_nodes)
            node['x'] = radius * 0.7 * (1 + 0.1 * len(entity_nodes))
            node['y'] = radius * 0.7 * (1 + 0.1 * len(entity_nodes))

        # 属性节点布局（围绕实体节点）
        for node in attribute_nodes:
            entity_name = node['id'].split('_')[0]
            parent_node = next((n for n in entity_nodes if n['id'] == entity_name), None)
            if parent_node:
                # 简单的相对位置
                node['x'] = parent_node['x'] + 50
                node['y'] = parent_node['y'] + len([n for n in attribute_nodes if n['id'].startswith(entity_name)]) * 30

        # 关系节点布局
        for node in relationship_nodes:
            # 放置在相关实体的中间位置
            parts = node['id'].split('-')
            source_entity = parts[0]
            target_entity = parts[2]

            source_node = next((n for n in entity_nodes if n['id'] == source_entity), None)
            target_node = next((n for n in entity_nodes if n['id'] == target_entity), None)

            if source_node and target_node:
                node['x'] = (source_node['x'] + target_node['x']) / 2
                node['y'] = (source_node['y'] + target_node['y']) / 2

        return nodes

    def export_as_data(self, graph_data: Dict[str, Any]) -> str:
        """
        导出为数据格式

        Args:
            graph_data: 图数据

        Returns:
            str: JSON 字符串
        """
        return str({
            'success': True,
            'data': graph_data,
            'metadata': {
                'total_nodes': len(graph_data['nodes']),
                'total_links': len(graph_data['links']),
                'generated_at': self._get_current_time()
            }
        })

    def _get_current_time(self) -> str:
        """获取当前时间"""
        from datetime import datetime
        return datetime.now().isoformat()


# 创建全局实例
er_parser_service = ERParserService()