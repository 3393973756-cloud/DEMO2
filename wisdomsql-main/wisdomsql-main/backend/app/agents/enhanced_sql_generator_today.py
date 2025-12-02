"""
🧠 增强型智能SQL生成器
Enhanced Intelligent SQL Generator

能力对齐Claude级别：
- 深度语义理解和上下文分析
- 智能实体识别和关系推断
- 完整的业务场景建模
- 高质量的SQL语句生成
"""

import re
import json
from typing import List, Dict, Any, Optional, Tuple, Set
from dataclasses import dataclass
from datetime import datetime
import logging

from app.models.schemas import (
    DatabaseSchema, Table, Column, DataType,
    Entity, Relationship, ERModel
)

logger = logging.getLogger(__name__)


@dataclass
class BusinessContext:
    """业务上下文信息"""
    domain: str  # 业务领域
    scale: str   # 业务规模
    complexity: str  # 复杂度
    user_roles: List[str]  # 用户角色
    core_workflows: List[str]  # 核心业务流程


@dataclass
class EntityPattern:
    """实体模式"""
    name: str
    keywords: List[str]
    attributes: List[Dict[str, Any]]
    relationships: List[str]
    business_rules: List[str]


class EnhancedSQLGenerator:
    """增强型SQL生成器"""

    def __init__(self):
        # 业务领域知识库
        self.business_domains = {
            '电商': {
                'patterns': self._init_ecommerce_patterns(),
                'common_tables': ['users', 'products', 'orders', 'categories', 'cart_items', 'reviews', 'payments'],
                'complexity_indicators': ['库存', '物流', '支付', '促销', '优惠券']
            },
            '博客': {
                'patterns': self._init_blog_patterns(),
                'common_tables': ['users', 'posts', 'categories', 'tags', 'comments', 'likes', 'follows'],
                'complexity_indicators': ['标签', '关注', '点赞', '收藏', '搜索']
            },
            '企业管理': {
                'patterns': self._init_enterprise_patterns(),
                'common_tables': ['employees', 'departments', 'positions', 'permissions', 'roles', 'audit_logs'],
                'complexity_indicators': ['审批', '权限', '组织架构', '工作流', '绩效']
            },
            '教育': {
                'patterns': self._init_education_patterns(),
                'common_tables': ['students', 'teachers', 'courses', 'enrollments', 'grades', 'assignments'],
                'complexity_indicators': ['选课', '成绩', '考勤', '课程', '作业']
            },
            '医疗': {
                'patterns': self._init_medical_patterns(),
                'common_tables': ['patients', 'doctors', 'appointments', 'medical_records', 'prescriptions'],
                'complexity_indicators': ['病历', '诊断', '处方', '检查', '医保']
            }
        }

        # 通用实体模式
        self.universal_patterns = self._init_universal_patterns()

        # 数据类型推断规则
        self.type_inference_rules = self._init_type_inference_rules()

        # 业务规则模板
        self.business_rule_templates = self._init_business_rule_templates()

    def _init_ecommerce_patterns(self) -> Dict[str, EntityPattern]:
        """初始化电商领域模式"""
        return {
            '用户': EntityPattern(
                name='user',
                keywords=['用户', '客户', '顾客', '会员', 'user', 'customer', 'member'],
                attributes=[
                    {'name': 'username', 'type': 'VARCHAR(50)', 'required': True, 'unique': True},
                    {'name': 'email', 'type': 'VARCHAR(100)', 'required': True, 'unique': True},
                    {'name': 'phone', 'type': 'VARCHAR(20)', 'required': False},
                    {'name': 'password_hash', 'type': 'VARCHAR(255)', 'required': True},
                    {'name': 'nickname', 'type': 'VARCHAR(50)', 'required': False},
                    {'name': 'avatar', 'type': 'VARCHAR(500)', 'required': False},
                    {'name': 'gender', 'type': 'TINYINT(1)', 'required': False, 'default': '0'},
                    {'name': 'birthday', 'type': 'DATE', 'required': False},
                    {'name': 'status', 'type': 'TINYINT(1)', 'required': True, 'default': 1},
                    {'name': 'register_source', 'type': 'VARCHAR(50)', 'required': False},
                    {'name': 'last_login_time', 'type': 'DATETIME', 'required': False}
                ],
                relationships=['订单', '购物车', '收货地址', '优惠券', '收藏'],
                business_rules=['用户名唯一', '邮箱格式验证', '密码加密存储']
            ),
            '商品': EntityPattern(
                name='product',
                keywords=['商品', '产品', '货物', 'item', 'product', 'goods', 'merchandise'],
                attributes=[
                    {'name': 'name', 'type': 'VARCHAR(200)', 'required': True},
                    {'name': 'description', 'type': 'TEXT', 'required': False},
                    {'name': 'price', 'type': 'DECIMAL(10,2)', 'required': True},
                    {'name': 'original_price', 'type': 'DECIMAL(10,2)', 'required': False},
                    {'name': 'cost_price', 'type': 'DECIMAL(10,2)', 'required': False},
                    {'name': 'stock_quantity', 'type': 'INT', 'required': True, 'default': 0},
                    {'name': 'min_stock', 'type': 'INT', 'required': True, 'default': 0},
                    {'name': 'sales_count', 'type': 'INT', 'required': True, 'default': 0},
                    {'name': 'view_count', 'type': 'INT', 'required': True, 'default': 0},
                    {'name': 'weight', 'type': 'DECIMAL(8,2)', 'required': False},
                    {'name': 'volume', 'type': 'DECIMAL(8,2)', 'required': False},
                    {'name': 'sku', 'type': 'VARCHAR(100)', 'required': True, 'unique': True},
                    {'name': 'barcode', 'type': 'VARCHAR(50)', 'required': False},
                    {'name': 'main_image', 'type': 'VARCHAR(500)', 'required': False},
                    {'name': 'status', 'type': 'TINYINT(1)', 'required': True, 'default': 1},
                    {'name': 'is_featured', 'type': 'BOOLEAN', 'required': True, 'default': False},
                    {'name': 'tags', 'type': 'VARCHAR(500)', 'required': False}
                ],
                relationships=['分类', '品牌', '商品规格', '商品图片', '库存记录'],
                business_rules=['价格不能为负数', '库存不能小于0', 'SKU唯一']
            ),
            '订单': EntityPattern(
                name='order',
                keywords=['订单', '订购', '采购', 'order', 'purchase'],
                attributes=[
                    {'name': 'order_no', 'type': 'VARCHAR(50)', 'required': True, 'unique': True},
                    {'name': 'user_id', 'type': 'BIGINT', 'required': True},
                    {'name': 'total_amount', 'type': 'DECIMAL(10,2)', 'required': True},
                    {'name': 'discount_amount', 'type': 'DECIMAL(10,2)', 'required': True, 'default': 0},
                    {'name': 'shipping_fee', 'type': 'DECIMAL(8,2)', 'required': True, 'default': 0},
                    {'name': 'payment_method', 'type': 'VARCHAR(50)', 'required': True},
                    {'name': 'payment_status', 'type': 'VARCHAR(20)', 'required': True, 'default': 'pending'},
                    {'name': 'order_status', 'type': 'VARCHAR(20)', 'required': True, 'default': 'pending'},
                    {'name': 'shipping_address', 'type': 'TEXT', 'required': True},
                    {'name': 'contact_name', 'type': 'VARCHAR(50)', 'required': True},
                    {'name': 'contact_phone', 'type': 'VARCHAR(20)', 'required': True},
                    {'name': 'remark', 'type': 'TEXT', 'required': False},
                    {'name': 'paid_at', 'type': 'DATETIME', 'required': False},
                    {'name': 'shipped_at', 'type': 'DATETIME', 'required': False},
                    {'name': 'delivered_at', 'type': 'DATETIME', 'required': False},
                    {'name': 'cancelled_at', 'type': 'DATETIME', 'required': False}
                ],
                relationships=['用户', '订单项', '支付记录', '物流信息', '订单状态日志'],
                business_rules=['订单号唯一', '订单金额>=0', '取消订单需要记录原因']
            )
        }

    def _init_blog_patterns(self) -> Dict[str, EntityPattern]:
        """初始化博客领域模式"""
        return {
            '文章': EntityPattern(
                name='post',
                keywords=['文章', '博客', '帖子', 'post', 'article', 'blog'],
                attributes=[
                    {'name': 'title', 'type': 'VARCHAR(200)', 'required': True},
                    {'name': 'slug', 'type': 'VARCHAR(200)', 'required': True, 'unique': True},
                    {'name': 'content', 'type': 'LONGTEXT', 'required': True},
                    {'name': 'excerpt', 'type': 'TEXT', 'required': False},
                    {'name': 'featured_image', 'type': 'VARCHAR(500)', 'required': False},
                    {'name': 'author_id', 'type': 'BIGINT', 'required': True},
                    {'name': 'category_id', 'type': 'BIGINT', 'required': False},
                    {'name': 'status', 'type': 'VARCHAR(20)', 'required': True, 'default': 'draft'},
                    {'name': 'post_type', 'type': 'VARCHAR(20)', 'required': True, 'default': 'post'},
                    {'name': 'comment_status', 'type': 'VARCHAR(20)', 'required': True, 'default': 'open'},
                    {'name': 'view_count', 'type': 'INT', 'required': True, 'default': 0},
                    {'name': 'like_count', 'type': 'INT', 'required': True, 'default': 0},
                    {'name': 'comment_count', 'type': 'INT', 'required': True, 'default': 0},
                    {'name': 'is_featured', 'type': 'BOOLEAN', 'required': True, 'default': False},
                    {'name': 'is_top', 'type': 'BOOLEAN', 'required': True, 'default': False},
                    {'name': 'published_at', 'type': 'DATETIME', 'required': False},
                    {'name': 'seo_title', 'type': 'VARCHAR(200)', 'required': False},
                    {'name': 'seo_description', 'type': 'VARCHAR(500)', 'required': False},
                    {'name': 'seo_keywords', 'type': 'VARCHAR(500)', 'required': False}
                ],
                relationships=['作者', '分类', '标签', '评论', '点赞'],
                business_rules=['标题不能为空', 'slug唯一', '发布时间不能早于创建时间']
            )
        }

    def _init_enterprise_patterns(self) -> Dict[str, EntityPattern]:
        """初始化企业管理模式"""
        return {
            '员工': EntityPattern(
                name='employee',
                keywords=['员工', '职员', '雇员', 'employee', 'staff', 'personnel'],
                attributes=[
                    {'name': 'employee_no', 'type': 'VARCHAR(50)', 'required': True, 'unique': True},
                    {'name': 'name', 'type': 'VARCHAR(50)', 'required': True},
                    {'name': 'email', 'type': 'VARCHAR(100)', 'required': True, 'unique': True},
                    {'name': 'phone', 'type': 'VARCHAR(20)', 'required': False},
                    {'name': 'department_id', 'type': 'BIGINT', 'required': True},
                    {'name': 'position_id', 'type': 'BIGINT', 'required': True},
                    {'name': 'manager_id', 'type': 'BIGINT', 'required': False},
                    {'name': 'hire_date', 'type': 'DATE', 'required': True},
                    {'name': 'employment_type', 'type': 'VARCHAR(20)', 'required': True},
                    {'name': 'salary', 'type': 'DECIMAL(10,2)', 'required': False},
                    {'name': 'status', 'type': 'VARCHAR(20)', 'required': True, 'default': 'active'},
                    {'name': 'work_location', 'type': 'VARCHAR(100)', 'required': False},
                    {'name': 'skills', 'type': 'TEXT', 'required': False},
                    {'name': 'emergency_contact', 'type': 'VARCHAR(100)', 'required': False},
                    {'name': 'emergency_phone', 'type': 'VARCHAR(20)', 'required': False}
                ],
                relationships=['部门', '职位', '直属上级', '薪资记录', '考勤记录', '绩效考核'],
                business_rules=['员工号唯一', '邮箱唯一', '入职日期不能晚于今天']
            )
        }

    def _init_education_patterns(self) -> Dict[str, EntityPattern]:
        """初始化教育领域模式"""
        return {
            '学生': EntityPattern(
                name='student',
                keywords=['学生', '学员', 'student', 'learner'],
                attributes=[
                    {'name': 'student_no', 'type': 'VARCHAR(50)', 'required': True, 'unique': True},
                    {'name': 'name', 'type': 'VARCHAR(50)', 'required': True},
                    {'name': 'email', 'type': 'VARCHAR(100)', 'required': False},
                    {'name': 'phone', 'type': 'VARCHAR(20)', 'required': False},
                    {'name': 'grade', 'type': 'VARCHAR(20)', 'required': False},
                    {'name': 'class_name', 'type': 'VARCHAR(50)', 'required': False},
                    {'name': 'major', 'type': 'VARCHAR(100)', 'required': False},
                    {'name': 'enrollment_date', 'type': 'DATE', 'required': True},
                    {'name': 'graduation_date', 'type': 'DATE', 'required': False},
                    {'name': 'status', 'type': 'VARCHAR(20)', 'required': True, 'default': 'active'},
                    {'name': 'gpa', 'type': 'DECIMAL(3,2)', 'required': False},
                    {'name': 'credits_earned', 'type': 'INT', 'required': True, 'default': 0},
                    {'name': 'parent_name', 'type': 'VARCHAR(50)', 'required': False},
                    {'name': 'parent_phone', 'type': 'VARCHAR(20)', 'required': False}
                ],
                relationships=['课程', '成绩', '考勤', '作业', '选课记录'],
                business_rules=['学号唯一', 'GPA范围0-4.0', '学分不能为负数']
            )
        }

    def _init_medical_patterns(self) -> Dict[str, EntityPattern]:
        """初始化医疗领域模式"""
        return {
            '患者': EntityPattern(
                name='patient',
                keywords=['患者', '病人', 'patient', 'sick_person'],
                attributes=[
                    {'name': 'patient_no', 'type': 'VARCHAR(50)', 'required': True, 'unique': True},
                    {'name': 'name', 'type': 'VARCHAR(50)', 'required': True},
                    {'name': 'gender', 'type': 'TINYINT(1)', 'required': True},
                    {'name': 'birth_date', 'type': 'DATE', 'required': True},
                    {'name': 'id_card', 'type': 'VARCHAR(18)', 'required': True, 'unique': True},
                    {'name': 'phone', 'type': 'VARCHAR(20)', 'required': True},
                    {'name': 'email', 'type': 'VARCHAR(100)', 'required': False},
                    {'name': 'address', 'type': 'TEXT', 'required': False},
                    {'name': 'emergency_contact', 'type': 'VARCHAR(50)', 'required': False},
                    {'name': 'emergency_phone', 'type': 'VARCHAR(20)', 'required': False},
                    {'name': 'blood_type', 'type': 'VARCHAR(10)', 'required': False},
                    {'name': 'allergies', 'type': 'TEXT', 'required': False},
                    {'name': 'medical_history', 'type': 'TEXT', 'required': False},
                    {'name': 'insurance_type', 'type': 'VARCHAR(50)', 'required': False},
                    {'name': 'insurance_no', 'type': 'VARCHAR(50)', 'required': False}
                ],
                relationships=['病历', '预约', '处方', '检查记录', '费用记录'],
                business_rules=['患者号唯一', '身份证号唯一', '年龄不能为负数']
            )
        }

    def _init_universal_patterns(self) -> Dict[str, EntityPattern]:
        """初始化通用实体模式"""
        return {
            '分类': EntityPattern(
                name='category',
                keywords=['分类', '类别', '种类', 'category', 'classification', 'type'],
                attributes=[
                    {'name': 'name', 'type': 'VARCHAR(100)', 'required': True},
                    {'name': 'description', 'type': 'TEXT', 'required': False},
                    {'name': 'parent_id', 'type': 'BIGINT', 'required': False},
                    {'name': 'level', 'type': 'INT', 'required': True, 'default': 1},
                    {'name': 'sort_order', 'type': 'INT', 'required': True, 'default': 0},
                    {'name': 'icon', 'type': 'VARCHAR(200)', 'required': False},
                    {'name': 'image', 'type': 'VARCHAR(500)', 'required': False},
                    {'name': 'is_active', 'type': 'BOOLEAN', 'required': True, 'default': True},
                    {'name': 'seo_keywords', 'type': 'VARCHAR(500)', 'required': False}
                ],
                relationships=['父分类', '子分类', '关联实体'],
                business_rules=['同级分类名称不能重复', '分类层级不能过深']
            ),
            '评论': EntityPattern(
                name='comment',
                keywords=['评论', '评价', 'review', 'comment', 'feedback', 'rating'],
                attributes=[
                    {'name': 'content', 'type': 'TEXT', 'required': True},
                    {'name': 'rating', 'type': 'DECIMAL(2,1)', 'required': False},
                    {'name': 'user_id', 'type': 'BIGINT', 'required': True},
                    {'name': 'target_type', 'type': 'VARCHAR(50)', 'required': True},
                    {'name': 'target_id', 'type': 'BIGINT', 'required': True},
                    {'name': 'parent_id', 'type': 'BIGINT', 'required': False},
                    {'name': 'status', 'type': 'VARCHAR(20)', 'required': True, 'default': 'approved'},
                    {'name': 'ip_address', 'type': 'VARCHAR(45)', 'required': False},
                    {'name': 'like_count', 'type': 'INT', 'required': True, 'default': 0},
                    {'name': 'report_count', 'type': 'INT', 'required': True, 'default': 0}
                ],
                relationships=['用户', '目标实体', '回复评论'],
                business_rules=['评分范围1-5', '不能回复自己的评论']
            )
        }

    def _init_type_inference_rules(self) -> Dict[str, Dict[str, Any]]:
        """初始化数据类型推断规则"""
        return {
            # 数值类型
            'numeric': {
                'keywords': ['价格', '金额', '费用', '成本', '工资', '薪资', '数量', '库存', '次数', 'count', 'price', 'amount', 'cost', 'salary', 'quantity', 'stock'],
                'mapping': {
                    'price': 'DECIMAL(10,2)',
                    'amount': 'DECIMAL(10,2)',
                    'cost': 'DECIMAL(10,2)',
                    'salary': 'DECIMAL(10,2)',
                    'quantity': 'INT',
                    'count': 'INT',
                    'stock': 'INT',
                    'score': 'DECIMAL(3,2)',
                    'rating': 'DECIMAL(2,1)',
                    'gpa': 'DECIMAL(3,2)',
                    'percentage': 'DECIMAL(5,2)'
                }
            },
            # 文本类型
            'text': {
                'keywords': ['名称', '标题', '描述', '内容', '详情', '备注', '说明', 'name', 'title', 'description', 'content', 'detail', 'remark'],
                'mapping': {
                    'name': 'VARCHAR(100)',
                    'title': 'VARCHAR(200)',
                    'description': 'TEXT',
                    'content': 'LONGTEXT',
                    'detail': 'TEXT',
                    'remark': 'VARCHAR(500)',
                    'summary': 'VARCHAR(500)',
                    'note': 'TEXT'
                }
            },
            # 时间类型
            'datetime': {
                'keywords': ['时间', '日期', '创建时间', '更新时间', '发布时间', 'time', 'date', 'created', 'updated', 'published'],
                'mapping': {
                    'created_at': 'DATETIME',
                    'updated_at': 'DATETIME',
                    'published_at': 'DATETIME',
                    'deleted_at': 'DATETIME',
                    'date': 'DATE',
                    'time': 'TIME',
                    'birthday': 'DATE',
                    'hire_date': 'DATE'
                }
            },
            # 标识类型
            'identifier': {
                'keywords': ['id', '编号', '号', '标识', 'id', 'number', 'code', 'identifier'],
                'mapping': {
                    'id': 'BIGINT',
                    'user_id': 'BIGINT',
                    'order_no': 'VARCHAR(50)',
                    'sku': 'VARCHAR(100)',
                    'barcode': 'VARCHAR(50)',
                    'student_no': 'VARCHAR(50)',
                    'employee_no': 'VARCHAR(50)',
                    'patient_no': 'VARCHAR(50)'
                }
            }
        }

    def _init_business_rule_templates(self) -> Dict[str, List[str]]:
        """初始化业务规则模板"""
        return {
            'user': [
                '用户名必须唯一',
                '邮箱格式必须正确',
                '密码必须加密存储',
                '手机号格式验证',
                '用户状态管理'
            ],
            'product': [
                '商品名称不能为空',
                '价格必须大于等于0',
                '库存不能为负数',
                'SKU必须唯一',
                '商品状态管理'
            ],
            'order': [
                '订单号必须唯一',
                '订单金额必须正确计算',
                '订单状态流转规则',
                '支付状态管理',
                '物流跟踪'
            ],
            'general': [
                '主键自增',
                '创建时间自动设置',
                '更新时间自动更新',
                '软删除机制',
                '数据完整性约束'
            ]
        }

    async def analyze_and_generate_sql(self, user_description: str, db_name: str = "generated_db") -> DatabaseSchema:
        """
        智能分析和生成SQL

        Args:
            user_description: 用户描述
            db_name: 数据库名称

        Returns:
            DatabaseSchema: 完整的数据库架构
        """
        logger.info(f"开始智能分析用户描述: {user_description[:100]}...")

        # 1. 业务上下文分析
        business_context = self._analyze_business_context(user_description)

        # 2. 智能实体识别
        entities = self._intelligent_entity_extraction(user_description, business_context)

        # 3. 关系推断
        relationships = self._infer_relationships(entities, user_description, business_context)

        # 4. 业务规则提取
        business_rules = self._extract_business_rules(user_description, entities, business_context)

        # 5. 生成中间表和关联表
        additional_tables = self._generate_association_tables(entities, relationships)

        # 6. 生成配置表
        config_tables = self._generate_config_tables(business_context)

        # 7. 合并所有表
        all_entities = entities + additional_tables + config_tables

        # 8. 构建E-R模型
        er_model = ERModel(
            name="智能生成模型",
            description=user_description,
            entities=all_entities,
            relationships=relationships
        )

        # 9. 生成SQL
        database_schema = self._generate_enhanced_sql(er_model, db_name, business_rules)

        logger.info(f"智能分析完成，生成 {len(all_entities)} 个表，{len(relationships)} 个关系")

        return database_schema

    def _analyze_business_context(self, description: str) -> BusinessContext:
        """分析业务上下文"""
        description_lower = description.lower()

        # 业务领域识别
        domain = '通用'
        for domain_name, domain_info in self.business_domains.items():
            if any(keyword in description_lower for keyword in domain_info['complexity_indicators']):
                domain = domain_name
                break

        # 规模分析
        scale = '小型'
        if any(word in description_lower for word in ['大', '复杂', '多', '企业级', '大型', 'complex', 'large', 'enterprise']):
            scale = '大型'
        elif any(word in description_lower for word in ['中', '中等', 'medium']):
            scale = '中型'

        # 复杂度分析
        complexity = '简单'
        complexity_words = ['审批', '权限', '多级', '层级', '复杂', '审批流', 'workflow', 'permission', 'hierarchy']
        if any(word in description_lower for word in complexity_words):
            complexity = '复杂'
        elif any(word in description_lower for word in ['管理', '系统', '平台']):
            complexity = '中等'

        # 用户角色识别
        user_roles = []
        role_keywords = {
            '管理员': ['管理员', 'admin', 'administrator'],
            '用户': ['用户', '客户', '顾客', 'user', 'customer'],
            '员工': ['员工', '职员', 'employee', 'staff'],
            '学生': ['学生', '学员', 'student'],
            '教师': ['教师', '老师', 'teacher', 'instructor'],
            '医生': ['医生', '大夫', 'doctor', 'physician'],
            '患者': ['患者', '病人', 'patient']
        }

        for role, keywords in role_keywords.items():
            if any(keyword in description_lower for keyword in keywords):
                user_roles.append(role)

        # 核心业务流程识别
        core_workflows = []
        workflow_keywords = {
            '注册登录': ['注册', '登录', 'register', 'login'],
            '下单购买': ['下单', '购买', '支付', 'order', 'purchase', 'payment'],
            '内容发布': ['发布', '文章', '博客', 'publish', 'post', 'article'],
            '审批流程': ['审批', '申请', 'approve', 'application'],
            '预约挂号': ['预约', '挂号', 'appointment', 'booking']
        }

        for workflow, keywords in workflow_keywords.items():
            if any(keyword in description_lower for keyword in keywords):
                core_workflows.append(workflow)

        return BusinessContext(
            domain=domain,
            scale=scale,
            complexity=complexity,
            user_roles=user_roles or ['用户'],
            core_workflows=core_workflows or ['基础操作']
        )

    def _intelligent_entity_extraction(self, description: str, context: BusinessContext) -> List[Entity]:
        """智能实体提取"""
        entities = []
        description_lower = description.lower()

        # 1. 基于业务领域的模式匹配
        domain_patterns = {}
        if context.domain in self.business_domains:
            domain_patterns = self.business_domains[context.domain]['patterns']

        # 2. 基于上下文的实体识别
        matched_patterns = {}

        # 业务领域模式
        for pattern_name, pattern in domain_patterns.items():
            if any(keyword in description_lower for keyword in pattern.keywords):
                matched_patterns[pattern_name] = pattern

        # 通用模式
        for pattern_name, pattern in self.universal_patterns.items():
            if any(keyword in description_lower for keyword in pattern.keywords):
                matched_patterns[pattern_name] = pattern

        # 3. 基于关键词密度和上下文的实体识别
        entity_keywords = self._extract_entity_keywords(description)
        for keyword in entity_keywords:
            if keyword not in matched_patterns:
                # 动态创建实体模式
                pattern = self._create_dynamic_entity_pattern(keyword, description, context)
                if pattern:
                    matched_patterns[keyword] = pattern

        # 4. 转换为Entity对象
        for pattern_name, pattern in matched_patterns.items():
            # 智能属性推断
            attributes = self._intelligent_attribute_inference(pattern, description, context)

            entity = Entity(
                name=pattern.name,
                description=f'{pattern_name}信息表',
                attributes=attributes,
                primary_key='id'
            )
            entities.append(entity)

        return entities

    def _extract_entity_keywords(self, description: str) -> List[str]:
        """提取实体关键词"""
        # 常见实体关键词
        entity_keywords = [
            '用户', '客户', '商品', '产品', '订单', '分类', '品牌', '评论',
            '文章', '博客', '标签', '分类', '员工', '部门', '职位', '角色',
            '学生', '课程', '教师', '成绩', '考试', '作业', '患者', '医生',
            '病历', '预约', '处方', '库存', '仓库', '供应商', '采购',
            '财务', '账单', '发票', '合同', '项目', '任务', '团队'
        ]

        found_keywords = []
        description_lower = description.lower()

        for keyword in entity_keywords:
            if keyword in description_lower:
                found_keywords.append(keyword)

        return found_keywords

    def _create_dynamic_entity_pattern(self, keyword: str, description: str, context: BusinessContext) -> Optional[EntityPattern]:
        """动态创建实体模式"""
        # 基础属性
        base_attributes = [
            {'name': 'name', 'type': 'VARCHAR(100)', 'required': True},
            {'name': 'description', 'type': 'TEXT', 'required': False},
            {'name': 'status', 'type': 'VARCHAR(20)', 'required': True, 'default': 'active'}
        ]

        # 根据关键词类型添加特定属性
        specific_attributes = []

        if '部门' in keyword or '科室' in keyword:
            specific_attributes.extend([
                {'name': 'parent_id', 'type': 'BIGINT', 'required': False},
                {'name': 'manager_id', 'type': 'BIGINT', 'required': False},
                {'name': 'level', 'type': 'INT', 'required': True, 'default': 1}
            ])
        elif '角色' in keyword or '权限' in keyword:
            specific_attributes.extend([
                {'name': 'code', 'type': 'VARCHAR(50)', 'required': True, 'unique': True},
                {'name': 'permissions', 'type': 'TEXT', 'required': False}
            ])
        elif '品牌' in keyword:
            specific_attributes.extend([
                {'name': 'logo', 'type': 'VARCHAR(500)', 'required': False},
                {'name': 'website', 'type': 'VARCHAR(200)', 'required': False}
            ])
        elif '标签' in keyword or 'tag' in keyword.lower():
            specific_attributes.extend([
                {'name': 'color', 'type': 'VARCHAR(20)', 'required': False},
                {'name': 'usage_count', 'type': 'INT', 'required': True, 'default': 0}
            ])

        if not specific_attributes:
            return None

        return EntityPattern(
            name=keyword.lower().replace(' ', '_'),
            keywords=[keyword],
            attributes=base_attributes + specific_attributes,
            relationships=[],
            business_rules=[f'{keyword}名称不能为空']
        )

    def _intelligent_attribute_inference(self, pattern: EntityPattern, description: str, context: BusinessContext) -> List[Dict[str, Any]]:
        """智能属性推断"""
        attributes = []
        description_lower = description.lower()

        # 1. 基础属性（每个实体都有）
        base_attributes = [
            {'name': 'id', 'type': 'BIGINT', 'required': True, 'primary_key': True, 'auto_increment': True},
            {'name': 'created_at', 'type': 'DATETIME', 'required': True, 'default': 'CURRENT_TIMESTAMP'},
            {'name': 'updated_at', 'type': 'DATETIME', 'required': True, 'default': 'CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP'}
        ]
        attributes.extend(base_attributes)

        # 2. 模式属性
        pattern_attributes = []
        for attr in pattern.attributes:
            pattern_attributes.append({
                'name': attr['name'],
                'type': attr['type'],
                'description': attr.get('description', f'{pattern.name}的{attr["name"]}'),
                'required': attr.get('required', False),
                'unique': attr.get('unique', False),
                'default': attr.get('default', None),
                'primary_key': attr.get('primary_key', False),
                'auto_increment': attr.get('auto_increment', False)
            })

        # 3. 基于描述的智能属性推断
        inferred_attributes = self._infer_attributes_from_description(description, pattern.name, context)

        # 4. 合并并去重属性
        all_attributes = pattern_attributes + inferred_attributes

        # 去重
        seen_names = set()
        unique_attributes = []
        for attr in all_attributes:
            if attr['name'] not in seen_names and attr['name'] not in ['id', 'created_at', 'updated_at']:
                seen_names.add(attr['name'])
                unique_attributes.append(attr)

        # 返回所有属性
        return base_attributes + unique_attributes

    def _infer_attributes_from_description(self, description: str, entity_name: str, context: BusinessContext) -> List[Dict[str, Any]]:
        """从描述中推断属性"""
        attributes = []
        description_lower = description.lower()

        # 通用属性推断
        common_attributes = {
            'name': {'type': 'VARCHAR(100)', 'required': True},
            'title': {'type': 'VARCHAR(200)', 'required': True},
            'content': {'type': 'TEXT', 'required': False},
            'description': {'type': 'TEXT', 'required': False},
            'status': {'type': 'VARCHAR(20)', 'required': True, 'default': 'active'},
            'type': {'type': 'VARCHAR(50)', 'required': False},
            'sort_order': {'type': 'INT', 'required': True, 'default': 0},
            'is_active': {'type': 'BOOLEAN', 'required': True, 'default': True}
        }

        # 检查描述中提到的属性
        for attr_name, attr_config in common_attributes.items():
            keywords = [attr_name, attr_name.replace('_', ' ')]
            if any(keyword in description_lower for keyword in keywords):
                attributes.append({
                    'name': attr_name,
                    'type': attr_config['type'],
                    'description': f'{entity_name}的{attr_name}',
                    'required': attr_config['required'],
                    'default': attr_config['default']
                })

        # 基于业务上下文的属性推断
        if context.domain == '电商':
            if entity_name in ['product', '商品']:
                if '价格' in description_lower or 'price' in description_lower:
                    attributes.append({'name': 'price', 'type': 'DECIMAL(10,2)', 'required': True, 'description': '商品价格'})
                if '库存' in description_lower or 'stock' in description_lower:
                    attributes.append({'name': 'stock_quantity', 'type': 'INT', 'required': True, 'default': 0, 'description': '库存数量'})

        return attributes

    def _infer_relationships(self, entities: List[Entity], description: str, context: BusinessContext) -> List[Relationship]:
        """智能关系推断"""
        relationships = []
        entity_names = [entity.name for entity in entities]
        description_lower = description.lower()

        # 1. 基于业务领域的关系模式
        domain_relationships = self._get_domain_relationship_patterns(context.domain)

        for rel_pattern in domain_relationships:
            if rel_pattern['source'] in entity_names and rel_pattern['target'] in entity_names:
                # 检查描述中是否包含关系关键词
                if any(keyword in description_lower for keyword in rel_pattern['keywords']):
                    relationships.append(Relationship(
                        source_entity=rel_pattern['source'],
                        target_entity=rel_pattern['target'],
                        relationship_type=rel_pattern['type'],
                        description=rel_pattern['description']
                    ))

        # 2. 基于实体名的关系推断
        inferred_relationships = self._infer_relationships_from_entities(entities)
        relationships.extend(inferred_relationships)

        # 3. 去重
        unique_relationships = []
        seen_relationships = set()

        for rel in relationships:
            rel_key = (rel.source_entity, rel.target_entity, rel.relationship_type)
            if rel_key not in seen_relationships:
                seen_relationships.add(rel_key)
                unique_relationships.append(rel)

        return unique_relationships

    def _get_domain_relationship_patterns(self, domain: str) -> List[Dict[str, Any]]:
        """获取领域关系模式"""
        if domain == '电商':
            return [
                {
                    'source': 'user',
                    'target': 'order',
                    'type': 'one-to-many',
                    'keywords': ['购买', '下单', '订单', 'buy', 'purchase'],
                    'description': '用户可以有多个订单'
                },
                {
                    'source': 'user',
                    'target': 'cart_item',
                    'type': 'one-to-many',
                    'keywords': ['购物车', 'cart'],
                    'description': '用户可以有多个购物车项'
                },
                {
                    'source': 'category',
                    'target': 'product',
                    'type': 'one-to-many',
                    'keywords': ['分类', 'category'],
                    'description': '分类下可以有多个商品'
                },
                {
                    'source': 'product',
                    'target': 'comment',
                    'type': 'one-to-many',
                    'keywords': ['评论', '评价', 'review', 'comment'],
                    'description': '商品可以有多个评论'
                }
            ]
        elif domain == '博客':
            return [
                {
                    'source': 'user',
                    'target': 'post',
                    'type': 'one-to-many',
                    'keywords': ['发布', '文章', '博客', 'publish', 'post'],
                    'description': '用户可以发布多篇文章'
                },
                {
                    'source': 'post',
                    'target': 'comment',
                    'type': 'one-to-many',
                    'keywords': ['评论', 'comment'],
                    'description': '文章可以有多个评论'
                },
                {
                    'source': 'category',
                    'target': 'post',
                    'type': 'one-to-many',
                    'keywords': ['分类', 'category'],
                    'description': '分类下可以有多篇文章'
                }
            ]

        return []

    def _infer_relationships_from_entities(self, entities: List[Entity]) -> List[Relationship]:
        """从实体推断关系"""
        relationships = []
        entity_names = [entity.name for entity in entities]

        # 通用关系推断规则
        relationship_rules = [
            # 用户相关
            {
                'condition': lambda e: 'user' in e,
                'target': 'comment',
                'type': 'one-to-many',
                'description': '用户可以发表评论'
            },
            {
                'condition': lambda e: 'user' in e,
                'target': 'order',
                'type': 'one-to-many',
                'description': '用户可以有多个订单'
            },
            # 分类相关
            {
                'condition': lambda e: 'category' in e,
                'target': 'category',
                'type': 'self-reference',
                'description': '分类可以有子分类'
            }
        ]

        for rule in relationship_rules:
            source_entities = [e for e in entities if rule['condition'](e.name)]
            target_entities = [e for e in entities if e.name == rule['target']]

            for source in source_entities:
                for target in target_entities:
                    if source.name != target.name or rule['type'] == 'self-reference':
                        relationships.append(Relationship(
                            source_entity=source.name,
                            target_entity=target.name,
                            relationship_type=rule['type'],
                            description=rule['description']
                        ))

        return relationships

    def _extract_business_rules(self, description: str, entities: List[Entity], context: BusinessContext) -> List[str]:
        """提取业务规则"""
        business_rules = []
        description_lower = description.lower()

        # 1. 基于业务领域的规则
        domain_rules = self._get_domain_business_rules(context.domain)
        business_rules.extend(domain_rules)

        # 2. 基于描述中的关键词提取规则
        rule_keywords = {
            '唯一': ['唯一', '不重复', 'unique', 'distinct'],
            '非空': ['非空', '必填', '不能为空', 'required', 'not null'],
            '格式': ['格式', '格式验证', 'format', 'validation'],
            '范围': ['范围', '限制', '最大', '最小', 'range', 'limit']
        }

        for rule_type, keywords in rule_keywords.items():
            if any(keyword in description_lower for keyword in keywords):
                rule_templates = self.business_rule_templates.get('general', [])
                for template in rule_templates:
                    if rule_type in template.lower():
                        business_rules.append(template)

        # 3. 基于实体的业务规则
        for entity in entities:
            entity_rules = self.business_rule_templates.get(entity.name, [])
            business_rules.extend(entity_rules)

        # 去重
        return list(set(business_rules))

    def _get_domain_business_rules(self, domain: str) -> List[str]:
        """获取领域业务规则"""
        domain_rules = {
            '电商': [
                '用户名必须唯一',
                '商品价格不能为负数',
                '库存数量不能小于0',
                '订单金额必须正确计算',
                '订单状态流转必须完整'
            ],
            '博客': [
                '文章标题不能为空',
                '文章内容不能为空',
                '用户名必须唯一',
                '评论内容不能为空'
            ],
            '企业管理': [
                '员工号必须唯一',
                '部门层级不能超过5级',
                '薪资信息需要保密',
                '权限控制必须严格'
            ],
            '教育': [
                '学号必须唯一',
                '成绩范围0-100分',
                '课程学分不能为负数',
                '选课时间不能冲突'
            ],
            '医疗': [
                '患者号必须唯一',
                '病历信息需要保密',
                '处方信息需要医生审核',
                '患者年龄不能为负数'
            ]
        }

        return domain_rules.get(domain, [])

    def _generate_association_tables(self, entities: List[Entity], relationships: List[Relationship]) -> List[Entity]:
        """生成中间表和关联表"""
        association_tables = []

        # 1. 多对多关系中间表
        many_to_many_rels = [rel for rel in relationships if rel.relationship_type == 'many-to-many']

        for rel in many_to_many_rels:
            table_name = f"{rel.source_entity}_{rel.target_entity}"

            association_table = Entity(
                name=table_name,
                description=f"{rel.source_entity}和{rel.target_entity}的关联表",
                attributes=[
                    {'name': 'id', 'type': 'BIGINT', 'primary_key': True, 'auto_increment': True, 'required': True},
                    {'name': f'{rel.source_entity}_id', 'type': 'BIGINT', 'required': True, 'description': f'{rel.source_entity}ID'},
                    {'name': f'{rel.target_entity}_id', 'type': 'BIGINT', 'required': True, 'description': f'{rel.target_entity}ID'},
                    {'name': 'created_at', 'type': 'DATETIME', 'required': True, 'default': 'CURRENT_TIMESTAMP'},
                    {'name': 'updated_at', 'type': 'DATETIME', 'required': True, 'default': 'CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP'}
                ],
                primary_key='id'
            )
            association_tables.append(association_table)

        # 2. 标签关联表
        if any('post' in e.name or 'product' in e.name for e in entities):
            tag_table = Entity(
                name='tag',
                description='标签表',
                attributes=[
                    {'name': 'id', 'type': 'BIGINT', 'primary_key': True, 'auto_increment': True, 'required': True},
                    {'name': 'name', 'type': 'VARCHAR(50)', 'required': True, 'unique': True},
                    {'name': 'color', 'type': 'VARCHAR(20)', 'required': False},
                    {'name': 'usage_count', 'type': 'INT', 'required': True, 'default': 0},
                    {'name': 'created_at', 'type': 'DATETIME', 'required': True, 'default': 'CURRENT_TIMESTAMP'}
                ],
                primary_key='id'
            )
            association_tables.append(tag_table)

            # 标签关联表
            for entity in entities:
                if 'post' in entity.name or 'product' in entity.name:
                    tag_rel_table = Entity(
                        name=f'{entity.name}_tag',
                        description=f'{entity.name}标签关联表',
                        attributes=[
                            {'name': 'id', 'type': 'BIGINT', 'primary_key': True, 'auto_increment': True, 'required': True},
                            {'name': f'{entity.name}_id', 'type': 'BIGINT', 'required': True},
                            {'name': 'tag_id', 'type': 'BIGINT', 'required': True},
                            {'name': 'created_at', 'type': 'DATETIME', 'required': True, 'default': 'CURRENT_TIMESTAMP'}
                        ],
                        primary_key='id'
                    )
                    association_tables.append(tag_rel_table)

        return association_tables

    def _generate_config_tables(self, context: BusinessContext) -> List[Entity]:
        """生成配置表"""
        config_tables = []

        # 1. 系统配置表
        system_config = Entity(
            name='system_config',
            description='系统配置表',
            attributes=[
                {'name': 'id', 'type': 'BIGINT', 'primary_key': True, 'auto_increment': True, 'required': True},
                {'name': 'config_key', 'type': 'VARCHAR(100)', 'required': True, 'unique': True},
                {'name': 'config_value', 'type': 'TEXT', 'required': False},
                {'name': 'config_type', 'type': 'VARCHAR(20)', 'required': True, 'default': 'string'},
                {'name': 'description', 'type': 'VARCHAR(500)', 'required': False},
                {'name': 'is_active', 'type': 'BOOLEAN', 'required': True, 'default': True},
                {'name': 'created_at', 'type': 'DATETIME', 'required': True, 'default': 'CURRENT_TIMESTAMP'},
                {'name': 'updated_at', 'type': 'DATETIME', 'required': True, 'default': 'CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP'}
            ],
            primary_key='id'
        )
        config_tables.append(system_config)

        # 2. 操作日志表
        if context.complexity in ['复杂', '中等']:
            operation_log = Entity(
                name='operation_log',
                description='操作日志表',
                attributes=[
                    {'name': 'id', 'type': 'BIGINT', 'primary_key': True, 'auto_increment': True, 'required': True},
                    {'name': 'user_id', 'type': 'BIGINT', 'required': False},
                    {'name': 'user_type', 'type': 'VARCHAR(20)', 'required': False},
                    {'name': 'operation_type', 'type': 'VARCHAR(50)', 'required': True},
                    {'name': 'target_type', 'type': 'VARCHAR(50)', 'required': True},
                    {'name': 'target_id', 'type': 'BIGINT', 'required': True},
                    {'name': 'operation_detail', 'type': 'TEXT', 'required': False},
                    {'name': 'ip_address', 'type': 'VARCHAR(45)', 'required': False},
                    {'name': 'user_agent', 'type': 'VARCHAR(500)', 'required': False},
                    {'name': 'created_at', 'type': 'DATETIME', 'required': True, 'default': 'CURRENT_TIMESTAMP'}
                ],
                primary_key='id'
            )
            config_tables.append(operation_log)

        # 3. 角色权限表（企业管理系统）
        if context.domain == '企业管理' or context.complexity == '复杂':
            role = Entity(
                name='role',
                description='角色表',
                attributes=[
                    {'name': 'id', 'type': 'BIGINT', 'primary_key': True, 'auto_increment': True, 'required': True},
                    {'name': 'name', 'type': 'VARCHAR(50)', 'required': True, 'unique': True},
                    {'name': 'code', 'type': 'VARCHAR(50)', 'required': True, 'unique': True},
                    {'name': 'description', 'type': 'VARCHAR(500)', 'required': False},
                    {'name': 'is_active', 'type': 'BOOLEAN', 'required': True, 'default': True},
                    {'name': 'created_at', 'type': 'DATETIME', 'required': True, 'default': 'CURRENT_TIMESTAMP'},
                    {'name': 'updated_at', 'type': 'DATETIME', 'required': True, 'default': 'CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP'}
                ],
                primary_key='id'
            )
            config_tables.append(role)

            permission = Entity(
                name='permission',
                description='权限表',
                attributes=[
                    {'name': 'id', 'type': 'BIGINT', 'primary_key': True, 'auto_increment': True, 'required': True},
                    {'name': 'name', 'type': 'VARCHAR(100)', 'required': True, 'unique': True},
                    {'name': 'code', 'type': 'VARCHAR(100)', 'required': True, 'unique': True},
                    {'name': 'resource', 'type': 'VARCHAR(100)', 'required': True},
                    {'name': 'action', 'type': 'VARCHAR(50)', 'required': True},
                    {'name': 'description', 'type': 'VARCHAR(500)', 'required': False},
                    {'name': 'is_active', 'type': 'BOOLEAN', 'required': True, 'default': True}
                ],
                primary_key='id'
            )
            config_tables.append(permission)

            # 角色权限关联表
            role_permission = Entity(
                name='role_permission',
                description='角色权限关联表',
                attributes=[
                    {'name': 'id', 'type': 'BIGINT', 'primary_key': True, 'auto_increment': True, 'required': True},
                    {'name': 'role_id', 'type': 'BIGINT', 'required': True},
                    {'name': 'permission_id', 'type': 'BIGINT', 'required': True},
                    {'name': 'created_at', 'type': 'DATETIME', 'required': True, 'default': 'CURRENT_TIMESTAMP'}
                ],
                primary_key='id'
            )
            config_tables.append(role_permission)

        return config_tables

    def _generate_enhanced_sql(self, er_model: ERModel, db_name: str, business_rules: List[str]) -> DatabaseSchema:
        """生成增强的SQL"""
        logger.info(f"开始生成增强SQL，数据库: {db_name}")

        # 1. 转换实体为表
        tables = []
        for entity in er_model.entities:
            table = self._entity_to_enhanced_table(entity, business_rules)
            tables.append(table)

        # 2. 处理关系，添加外键约束
        self._add_enhanced_foreign_keys(tables, er_model.relationships)

        # 3. 生成智能索引
        self._add_intelligent_indexes(tables, er_model.relationships, business_rules)

        # 4. 生成SQL语句
        sql_statements = self._generate_enhanced_sql_statements(tables, db_name, business_rules)

        # 5. 生成数据库架构
        database_schema = DatabaseSchema(
            name=db_name,
            description=f"基于AI智能分析生成的数据库，包含 {len(tables)} 个表",
            tables=tables,
            sql_statements=sql_statements
        )

        logger.info(f"增强SQL生成完成，共生成 {len(tables)} 个表，{len(sql_statements)} 条语句")

        return database_schema

    def _entity_to_enhanced_table(self, entity: Entity, business_rules: List[str]) -> Table:
        """将实体转换为增强表"""
        columns = []

        for attr in entity.attributes:
            # 智能数据类型推断
            data_type = self._enhanced_type_inference(attr, business_rules)

            column = Column(
                name=attr['name'],
                data_type=data_type,
                length=self._get_enhanced_column_length(attr, data_type),
                nullable=not attr.get('required', False),
                primary_key=attr.get('primary_key', False),
                auto_increment=attr.get('auto_increment', False),
                default=attr.get('default'),
                comment=attr.get('description', f"{entity.name}的{attr['name']}")
            )
            columns.append(column)

        # 添加业务约束
        if '唯一' in ' '.join(business_rules) and any('用户名' in attr.get('description', '') or '邮箱' in attr.get('description', '') for attr in entity.attributes):
            # 为用户名和邮箱添加唯一索引
            for column in columns:
                if column.name in ['username', 'email']:
                    column.comment += " (唯一约束)"

        table = Table(
            name=entity.name.lower().replace(' ', '_'),
            comment=entity.description,
            columns=columns,
            indexes=[],
            foreign_keys=[]
        )

        return table

    def _enhanced_type_inference(self, attr: Dict[str, Any], business_rules: List[str]) -> DataType:
        """增强的数据类型推断"""
        attr_name = attr['name'].lower()
        attr_type = attr.get('type', '').upper()

        # 如果已经指定了类型，优先使用
        if attr_type:
            type_mapping = {
                'BIGINT': DataType.BIGINT,
                'INT': DataType.INT,
                'VARCHAR': DataType.VARCHAR,
                'TEXT': DataType.TEXT,
                'LONGTEXT': DataType.TEXT,
                'DECIMAL': DataType.DECIMAL,
                'DATETIME': DataType.DATETIME,
                'DATE': DataType.DATE,
                'BOOLEAN': DataType.BOOLEAN,
                'JSON': DataType.JSON
            }

            for key, dtype in type_mapping.items():
                if key in attr_type:
                    return dtype

        # 增强的类型推断规则
        if 'id' in attr_name and 'user' in attr_name:
            return DataType.BIGINT
        elif 'id' in attr_name:
            return DataType.BIGINT
        elif any(keyword in attr_name for keyword in ['price', 'amount', 'cost', 'salary', 'fee']):
            return DataType.DECIMAL
        elif any(keyword in attr_name for keyword in ['count', 'quantity', 'stock', 'number']):
            return DataType.INT
        elif any(keyword in attr_name for keyword in ['time', 'date', 'created', 'updated', 'published']):
            return DataType.DATETIME
        elif any(keyword in attr_name for keyword in ['content', 'description', 'detail', 'remark']):
            return DataType.TEXT
        elif any(keyword in attr_name for keyword in ['status', 'type', 'state']):
            return DataType.VARCHAR
        elif any(keyword in attr_name for keyword in ['active', 'enable', 'featured', 'is_']):
            return DataType.BOOLEAN
        elif any(keyword in attr_name for keyword in ['config', 'setting', 'metadata']):
            return DataType.JSON
        else:
            return DataType.VARCHAR

    def _get_enhanced_column_length(self, attr: Dict[str, Any], data_type: DataType) -> Optional[int]:
        """获取增强的列长度"""
        attr_name = attr['name'].lower()
        attr_type = attr.get('type', '')

        # 从属性类型中提取长度
        if '(' in attr_type and ')' in attr_type:
            length_str = attr_type.split('(')[1].split(')')[0]
            try:
                return int(length_str)
            except ValueError:
                pass

        # 基于字段名的智能长度设置
        if data_type == DataType.VARCHAR:
            length_mapping = {
                'username': 50,
                'email': 100,
                'phone': 20,
                'name': 100,
                'title': 200,
                'sku': 100,
                'barcode': 50,
                'order_no': 50,
                'status': 20,
                'type': 50,
                'code': 50,
                'color': 20,
                'avatar': 500,
                'image': 500,
                'url': 500
            }

            for key, length in length_mapping.items():
                if key in attr_name:
                    return length

            return 255  # 默认长度

        elif data_type == DataType.DECIMAL:
            if 'price' in attr_name or 'amount' in attr_name:
                return '10,2'
            elif 'rating' in attr_name or 'score' in attr_name:
                return '3,2'
            elif 'percentage' in attr_name:
                return '5,2'
            else:
                return '10,2'

        return None

    def _add_enhanced_foreign_keys(self, tables: List[Table], relationships: List[Relationship]):
        """添加增强的外键约束"""
        table_map = {table.name: table for table in tables}

        for rel in relationships:
            source_table = table_map.get(rel.source_entity)
            target_table = table_map.get(rel.target_entity)

            if not source_table or not target_table:
                continue

            # 生成外键列名
            fk_column_name = f"{rel.target_entity}_id"

            # 检查是否已存在该列
            if not any(col.name == fk_column_name for col in source_table.columns):
                fk_column = Column(
                    name=fk_column_name,
                    data_type=DataType.BIGINT,
                    length=None,
                    nullable=True,
                    primary_key=False,
                    auto_increment=False,
                    default=None,
                    comment=f"{rel.target_entity}外键"
                )
                source_table.columns.append(fk_column)

            # 添加外键约束
            fk_constraint = f"FOREIGN KEY ({fk_column_name}) REFERENCES {target_table.name} (id) ON DELETE SET NULL"
            source_table.foreign_keys.append(fk_constraint)

    def _add_intelligent_indexes(self, tables: List[Table], relationships: List[Relationship], business_rules: List[str]):
        """添加智能索引"""
        for table in tables:
            # 1. 主键索引（自动创建）

            # 2. 外键索引
            for fk in table.foreign_keys:
                if "FOREIGN KEY (" in fk:
                    fk_column = fk.split("FOREIGN KEY (")[1].split(")")[0]
                    index_name = f"idx_{table.name}_{fk_column}"
                    table.indexes.append(f"CREATE INDEX {index_name} ON {table.name} ({fk_column})")

            # 3. 常用查询字段索引
            common_index_fields = ['username', 'email', 'status', 'type', 'created_at', 'updated_at']
            for column in table.columns:
                if column.name in common_index_fields:
                    index_name = f"idx_{table.name}_{column.name}"
                    table.indexes.append(f"CREATE INDEX {index_name} ON {table.name} ({column.name})")

            # 4. 唯一索引
            unique_fields = ['username', 'email', 'sku', 'order_no']
            for column in table.columns:
                if column.name in unique_fields and 'unique' in column.comment.lower():
                    index_name = f"uk_{table.name}_{column.name}"
                    table.indexes.append(f"CREATE UNIQUE INDEX {index_name} ON {table.name} ({column.name})")

            # 5. 复合索引（基于业务规则）
            if 'user' in table.name or 'order' in table.name:
                # 用户表复合索引
                if any(col.name == 'status' for col in table.columns) and any(col.name == 'created_at' for col in table.columns):
                    table.indexes.append(f"CREATE INDEX idx_{table.name}_status_created ON {table.name} (status, created_at)")

    def _generate_enhanced_sql_statements(self, tables: List[Table], db_name: str, business_rules: List[str]) -> List[str]:
        """生成增强的SQL语句"""
        statements = []

        # 1. 文件头注释
        statements.extend([
            f"-- 数据库: {db_name}",
            f"-- 智能生成于 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"-- 生成器: Enhanced Intelligent SQL Generator (Claude Level)",
            f"-- 业务规则: {'; '.join(business_rules[:3])}" if business_rules else "",
            f"-- 表数量: {len(tables)}",
            "",
            f"-- 创建数据库",
            f"CREATE DATABASE IF NOT EXISTS `{db_name}` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;",
            f"USE `{db_name}`;",
            ""
        ])

        # 2. 建表语句
        for i, table in enumerate(tables, 1):
            statements.extend([
                f"-- 表 {i}: {table.comment or table.name}",
                self._generate_enhanced_create_table_sql(table),
                ""
            ])

        # 3. 索引语句
        statements.append("-- 索引定义")
        for table in tables:
            if table.indexes:
                statements.extend(table.indexes)
                statements.append("")

        # 4. 初始数据（如果有）
        initial_data = self._generate_initial_data(tables)
        if initial_data:
            statements.extend([
                "-- 初始数据",
                ""
            ])
            statements.extend(initial_data)

        # 5. 性能优化建议
        optimization_tips = self._generate_optimization_tips(tables, business_rules)
        if optimization_tips:
            statements.extend([
                "-- 性能优化建议",
                ""
            ])
            statements.extend(optimization_tips)

        return statements

    def _generate_enhanced_create_table_sql(self, table: Table) -> str:
        """生成增强的建表语句"""
        sql_lines = [f"CREATE TABLE `{table.name}` ("]
        column_definitions = []

        # 添加列定义
        for column in table.columns:
            col_def = f"  `{column.name}` {column.data_type.value}"

            # 添加长度
            if column.length and 'VARCHAR' in column.data_type.value:
                col_def += f"({column.length})"
            elif column.length and 'DECIMAL' in column.data_type.value:
                col_def += f"({column.length})"

            # 添加约束
            if not column.nullable:
                col_def += " NOT NULL"

            if column.primary_key:
                col_def += " PRIMARY KEY"

            if column.auto_increment:
                col_def += " AUTO_INCREMENT"

            if column.default:
                col_def += f" DEFAULT {column.default}"

            # 添加注释
            if column.comment:
                # 转义单引号
                safe_comment = str(column.comment).replace("'", "''")
                col_def += f" COMMENT '{safe_comment}'"

            column_definitions.append(col_def)

        # 添加外键约束
        if table.foreign_keys:
            column_definitions.extend([f"  {fk}" for fk in table.foreign_keys])

        sql_lines.append(",\n".join(column_definitions))

        # 添加表注释和引擎配置
        table_options = []
        if table.comment:
            safe_comment = str(table.comment).replace("'", "''")
            table_options.append(f" COMMENT='{safe_comment}'")

        table_options.append(" ENGINE=InnoDB")
        table_options.append(" DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci")

        sql_lines.append(")".join(table_options) + ";")

        return "\n".join(sql_lines)

    def _generate_initial_data(self, tables: List[Table]) -> List[str]:
        """生成初始数据"""
        initial_data = []

        # 系统配置初始数据
        system_config_table = next((t for t in tables if t.name == 'system_config'), None)
        if system_config_table:
            initial_data.extend([
                "-- 系统配置初始数据",
                "INSERT INTO `system_config` (`config_key`, `config_value`, `config_type`, `description`) VALUES",
                "('site_name', '智能数据库系统', 'string', '网站名称'),",
                "('max_upload_size', '10485760', 'integer', '最大上传文件大小(字节)'),",
                "('default_page_size', '20', 'integer', '默认分页大小'),",
                "('maintenance_mode', 'false', 'boolean', '维护模式');",
                ""
            ])

        return initial_data

    def _generate_optimization_tips(self, tables: List[Table], business_rules: List[str]) -> List[str]:
        """生成性能优化建议"""
        tips = [
            "-- 性能优化建议",
            "-- 1. 定期执行 OPTIMIZE TABLE 优化表结构",
            "-- 2. 根据实际查询需求调整索引策略",
            "-- 3. 大文本字段考虑单独存储",
            "-- 4. 定期备份数据",
            "-- 5. 监控慢查询日志",
            ""
        ]

        # 基于表数量的建议
        if len(tables) > 20:
            tips.insert(1, "-- 0. 表数量较多，建议考虑分库分表策略")

        return tips


# 创建全局实例
enhanced_sql_generator = EnhancedSQLGenerator()