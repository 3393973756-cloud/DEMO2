"""
🧠 用户需求分析智能体

负责：
1. 自然语言需求解析
2. 实体识别与关系抽取
3. 数据类型推断
4. 业务规则提取
5. 约束条件分析
"""

import json
import re
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
import logging

from app.core.config import settings
from app.models.schemas import (
    UserRequest, AnalysisResult, Entity, Relationship,
    RequestType, DataType
)

logger = logging.getLogger(__name__)


@dataclass
class EntityExtraction:
    """实体抽取结果"""
    name: str
    attributes: List[Dict[str, Any]]
    description: str


@dataclass
class RelationshipExtraction:
    """关系抽取结果"""
    source: str
    target: str
    relationship_type: str
    description: str


class RequirementAnalyzer:
    """用户需求分析器"""

    def __init__(self):
        # 实体关键词映射
        self.entity_keywords = {
            '用户': 'user',
            '客户': 'customer',
            '订单': 'order',
            '商品': 'product',
            '产品': 'product',
            '分类': 'category',
            '部门': 'department',
            '员工': 'employee',
            '学生': 'student',
            '课程': 'course',
            '教师': 'teacher',
            '库存': 'inventory',
            '供应商': 'supplier',
            '购物车': 'cart',
            '评论': 'comment',
            '评分': 'rating',
            '地址': 'address',
            '支付': 'payment',
            '物流': 'logistics',
            '发票': 'invoice',
            '角色': 'role',
            '权限': 'permission'
        }

        # 数据类型映射
        self.data_type_mapping = {
            r'ID|id|编号': 'INT',
            r'姓名|名称|标题': 'VARCHAR(255)',
            r'价格|金额|费用': 'DECIMAL(10,2)',
            r'数量|计数|库存': 'INT',
            r'日期|时间|创建时间|更新时间': 'DATETIME',
            r'描述|内容|详情': 'TEXT',
            r'状态|类型|级别': 'VARCHAR(50)',
            r'邮箱|邮件': 'VARCHAR(255)',
            r'电话|手机': 'VARCHAR(20)',
            r'密码|密钥': 'VARCHAR(255)',
            r'地址|位置': 'VARCHAR(500)',
            r'链接|URL': 'VARCHAR(500)',
            r'图片|头像|照片': 'VARCHAR(500)',
            r'开关|是否|启用': 'BOOLEAN',
            r'评分|分数|星级': 'DECIMAL(3,2)',
            r'权重|比例|百分比': 'DECIMAL(5,2)'
        }

    async def analyze_requirement(self, user_request: UserRequest) -> AnalysisResult:
        """
        分析用户需求

        Args:
            user_request: 用户请求

        Returns:
            AnalysisResult: 分析结果
        """
        logger.info(f"开始分析用户需求: {user_request.user_input[:100]}...")

        try:
            # 1. 实体识别
            entities = await self._extract_entities(user_request.user_input)

            # 2. 关系抽取
            relationships = await self._extract_relationships(user_request.user_input, entities)

            # 3. 业务规则提取
            business_rules = await self._extract_business_rules(user_request.user_input)

            # 4. 约束条件分析
            constraints = await self._extract_constraints(user_request.user_input)

            # 5. 数据流分析
            data_flow = await self._analyze_data_flow(user_request.user_input, entities, relationships)

            analysis_result = AnalysisResult(
                entities=[Entity(**entity) for entity in entities],
                relationships=[Relationship(**rel) for rel in relationships],
                business_rules=business_rules,
                constraints=constraints,
                data_flow=data_flow
            )

            logger.info(f"需求分析完成，识别出 {len(entities)} 个实体，{len(relationships)} 个关系")

            return analysis_result

        except Exception as e:
            logger.error(f"需求分析失败: {str(e)}")
            # 返回基础分析结果
            return AnalysisResult(
                entities=[],
                relationships=[],
                business_rules=[],
                constraints=[],
                data_flow="分析失败，请检查输入格式"
            )

    async def _extract_entities(self, user_input: str) -> List[Dict[str, Any]]:
        """提取实体"""
        entities = []

        # 1. 基于关键词匹配的实体识别
        for chinese_keyword, english_keyword in self.entity_keywords.items():
            if chinese_keyword in user_input:
                entity_name = english_keyword
                entity_desc = self._get_entity_description(chinese_keyword)
                attributes = await self._extract_entity_attributes(user_input, entity_name, chinese_keyword)

                entities.append({
                    "name": entity_name,
                    "description": entity_desc,
                    "attributes": attributes,
                    "primary_key": "id" if any(attr["name"] == "id" for attr in attributes) else None
                })

        # 2. 基于规则的实体识别
        rule_entities = await self._rule_based_entity_extraction(user_input)
        entities.extend(rule_entities)

        # 3. 去重和合并
        entities = self._deduplicate_entities(entities)

        return entities

    async def _extract_entity_attributes(self, user_input: str, entity_name: str, chinese_keyword: str) -> List[Dict[str, Any]]:
        """提取实体属性"""
        attributes = []

        # 基础属性（每个实体通常都有）
        attributes.extend([
            {"name": "id", "type": "INT", "description": "主键ID", "primary_key": True, "auto_increment": True},
            {"name": "created_at", "type": "DATETIME", "description": "创建时间"},
            {"name": "updated_at", "type": "DATETIME", "description": "更新时间"}
        ])

        # 基于实体类型添加特定属性
        entity_specific_attrs = self._get_entity_specific_attributes(entity_name, user_input)
        attributes.extend(entity_specific_attrs)

        # 从用户输入中提取额外属性
        extracted_attrs = self._extract_attributes_from_text(user_input, chinese_keyword)
        attributes.extend(extracted_attrs)

        # 去重
        seen = set()
        unique_attrs = []
        for attr in attributes:
            attr_key = attr["name"]
            if attr_key not in seen:
                seen.add(attr_key)
                unique_attrs.append(attr)

        return unique_attrs

    def _get_entity_specific_attributes(self, entity_name: str, user_input: str) -> List[Dict[str, Any]]:
        """获取实体特定属性"""
        entity_attrs_map = {
            "user": [
                {"name": "username", "type": "VARCHAR(50)", "description": "用户名"},
                {"name": "email", "type": "VARCHAR(255)", "description": "邮箱"},
                {"name": "password", "type": "VARCHAR(255)", "description": "密码"},
                {"name": "phone", "type": "VARCHAR(20)", "description": "电话"},
                {"name": "status", "type": "VARCHAR(20)", "description": "状态", "default": "active"}
            ],
            "product": [
                {"name": "name", "type": "VARCHAR(255)", "description": "商品名称"},
                {"name": "description", "type": "TEXT", "description": "商品描述"},
                {"name": "price", "type": "DECIMAL(10,2)", "description": "价格"},
                {"name": "stock", "type": "INT", "description": "库存数量"},
                {"name": "category_id", "type": "INT", "description": "分类ID"},
                {"name": "image_url", "type": "VARCHAR(500)", "description": "商品图片"}
            ],
            "order": [
                {"name": "order_no", "type": "VARCHAR(50)", "description": "订单号"},
                {"name": "user_id", "type": "INT", "description": "用户ID"},
                {"name": "total_amount", "type": "DECIMAL(10,2)", "description": "订单总额"},
                {"name": "status", "type": "VARCHAR(20)", "description": "订单状态"},
                {"name": "shipping_address", "type": "VARCHAR(500)", "description": "配送地址"}
            ],
            "category": [
                {"name": "name", "type": "VARCHAR(255)", "description": "分类名称"},
                {"name": "parent_id", "type": "INT", "description": "父分类ID"},
                {"name": "sort_order", "type": "INT", "description": "排序"},
                {"name": "description", "type": "TEXT", "description": "分类描述"}
            ]
        }

        return entity_attrs_map.get(entity_name, [])

    def _extract_attributes_from_text(self, user_input: str, chinese_keyword: str) -> List[Dict[str, Any]]:
        """从文本中提取属性"""
        attributes = []

        # 查找包含实体的句子
        entity_sentences = re.findall(rf'[^。！？\n]*{chinese_keyword}[^。！？\n]*[。！？\n]?', user_input, re.IGNORECASE)

        for sentence in entity_sentences:
            # 寻找属性关键词
            for pattern, data_type in self.data_type_mapping.items():
                matches = re.findall(pattern, sentence, re.IGNORECASE)
                for match in matches:
                    # 简单的属性名推断
                    attr_name = self._infer_attribute_name(match, sentence)
                    if attr_name:
                        attributes.append({
                            "name": attr_name,
                            "type": data_type,
                            "description": f"从需求描述中提取的属性: {match}"
                        })

        return attributes

    def _infer_attribute_name(self, keyword: str, sentence: str) -> Optional[str]:
        """推断属性名"""
        # 简单的英文名映射
        name_mapping = {
            '姓名': 'name',
            '名称': 'name',
            '标题': 'title',
            '价格': 'price',
            '金额': 'amount',
            '数量': 'quantity',
            '日期': 'date',
            '时间': 'time',
            '描述': 'description',
            '状态': 'status',
            '类型': 'type',
            '邮箱': 'email',
            '电话': 'phone',
            '地址': 'address'
        }

        for chinese, english in name_mapping.items():
            if chinese in keyword:
                return english

        # 简单转换：使用英文单词
        simple_mapping = {
            'ID': 'id',
            '编号': 'code',
            '标题': 'title',
            '内容': 'content',
            '链接': 'url'
        }

        return simple_mapping.get(keyword, keyword.lower())

    async def _extract_relationships(self, user_input: str, entities: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """提取实体关系"""
        relationships = []

        # 基于规则的关系识别
        entity_names = [entity["name"] for entity in entities]

        # 常见关系模式
        relationship_patterns = [
            {
                "pattern": r"(用户|客户).*(订单|购买)",
                "source": "user",
                "target": "order",
                "type": "one-to-many",
                "description": "用户可以下多个订单"
            },
            {
                "pattern": r"订单.*(商品|产品)",
                "source": "order",
                "target": "product",
                "type": "many-to-many",
                "description": "订单包含多个商品"
            },
            {
                "pattern": r"商品.*(分类)",
                "source": "category",
                "target": "product",
                "type": "one-to-many",
                "description": "分类下有多个商品"
            },
            {
                "pattern": r"部门.*(员工)",
                "source": "department",
                "target": "employee",
                "type": "one-to-many",
                "description": "部门有多个员工"
            }
        ]

        for pattern_info in relationship_patterns:
            if re.search(pattern_info["pattern"], user_input, re.IGNORECASE):
                if pattern_info["source"] in entity_names and pattern_info["target"] in entity_names:
                    relationships.append({
                        "source_entity": pattern_info["source"],
                        "target_entity": pattern_info["target"],
                        "relationship_type": pattern_info["type"],
                        "description": pattern_info["description"]
                    })

        return relationships

    async def _extract_business_rules(self, user_input: str) -> List[str]:
        """提取业务规则"""
        business_rules = []

        # 规则关键词
        rule_keywords = [
            "必须", "应该", "需要", "要求", "规则", "限制", "约束",
            "只能", "不能", "禁止", "允许", "验证", "检查"
        ]

        sentences = re.split(r'[。！？\n]', user_input)

        for sentence in sentences:
            sentence = sentence.strip()
            if sentence and any(keyword in sentence for keyword in rule_keywords):
                business_rules.append(sentence)

        return business_rules

    async def _extract_constraints(self, user_input: str) -> List[str]:
        """提取约束条件"""
        constraints = []

        # 约束关键词
        constraint_keywords = [
            "唯一", "不重复", "非空", "必填", "默认值", "长度限制",
            "格式", "范围", "最大", "最小", "超过", "小于"
        ]

        sentences = re.split(r'[。！？\n]', user_input)

        for sentence in sentences:
            sentence = sentence.strip()
            if sentence and any(keyword in sentence for keyword in constraint_keywords):
                constraints.append(sentence)

        return constraints

    async def _analyze_data_flow(self, user_input: str, entities: List[Dict[str, Any]], relationships: List[Dict[str, Any]]) -> str:
        """分析数据流"""
        data_flow_desc = []

        if entities:
            data_flow_desc.append(f"系统包含 {len(entities)} 个主要实体：{', '.join([e['name'] for e in entities])}")

        if relationships:
            data_flow_desc.append(f"实体间存在 {len(relationships)} 种关系")
            for rel in relationships:
                data_flow_desc.append(f"- {rel['source_entity']} -> {rel['target_entity']} ({rel['relationship_type']})")

        # 添加业务流程描述
        if "订单" in user_input:
            data_flow_desc.append("典型业务流程：用户下单 -> 订单处理 -> 商品出库 -> 物流配送")

        if "用户" in user_input and "注册" in user_input:
            data_flow_desc.append("用户注册流程：填写信息 -> 邮箱验证 -> 账户激活")

        return "; ".join(data_flow_desc) if data_flow_desc else "数据流程信息不足，需要更详细的需求描述"

    async def _rule_based_entity_extraction(self, user_input: str) -> List[Dict[str, Any]]:
        """基于规则的实体提取"""
        entities = []

        # 简单的实体识别规则
        entity_patterns = {
            '用户信息': 'user_info',
            '产品信息': 'product_info',
            '订单信息': 'order_info',
            '登录信息': 'login_info',
            '基本信息': 'basic_info'
        }

        for pattern, entity_name in entity_patterns.items():
            if pattern in user_input and entity_name not in [e['name'] for e in entities]:
                entities.append({
                    "name": entity_name,
                    "description": f"{pattern}相关数据",
                    "attributes": [
                        {"name": "id", "type": "INT", "description": "主键ID", "primary_key": True},
                        {"name": "data", "type": "TEXT", "description": "数据内容"},
                        {"name": "created_at", "type": "DATETIME", "description": "创建时间"}
                    ]
                })

        return entities

    def _get_entity_description(self, chinese_keyword: str) -> str:
        """获取实体描述"""
        descriptions = {
            '用户': '系统用户信息',
            '客户': '客户基本信息',
            '订单': '订单信息',
            '商品': '商品信息',
            '产品': '产品信息',
            '分类': '商品分类',
            '部门': '组织部门',
            '员工': '员工信息',
            '学生': '学生信息',
            '课程': '课程信息',
            '教师': '教师信息'
        }
        return descriptions.get(chinese_keyword, f'{chinese_keyword}相关信息')

    def _deduplicate_entities(self, entities: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """去重实体"""
        seen_names = set()
        unique_entities = []

        for entity in entities:
            if entity["name"] not in seen_names:
                seen_names.add(entity["name"])
                unique_entities.append(entity)

        return unique_entities


# 创建全局实例
requirement_analyzer = RequirementAnalyzer()