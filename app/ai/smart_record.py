"""
AI 财务助手 - 智能记账模块
支持自然语言记录消费
"""
import re
import json
from datetime import datetime
from typing import Dict, Optional, Tuple
from app.extensions import db
from app.models.transaction import Transaction
from app.models.category import Category


class SmartRecordProcessor:
    """智能记账处理器"""
    
    def __init__(self):
        # 支出关键词
        self.expense_keywords = [
            '花', '花费', '消费', '购买', '买', '支付', '付', '支出',
            '用了', '花了', '消费了', '买了'
        ]
        
        # 收入关键词
        self.income_keywords = [
            '收入', '收到', '得到', '获得', '赚了', '挣了',
            '工资', '奖金', '红包', '转账', '收款'
        ]
        
        # 平台关键词
        self.platform_keywords = {
            '拼多多': '购物',
            '淘宝': '购物',
            '京东': '购物',
            '美团': '餐饮',
            '饿了么': '餐饮',
            '滴滴': '交通',
            '微信': '其他',
            '支付宝': '其他',
            '现金': '其他'
        }
        
        # 商品分类映射
        self.item_category_map = {
            '面包': '餐饮',
            '饭': '餐饮',
            '菜': '餐饮',
            '零食': '餐饮',
            '衣服': '购物',
            '鞋': '购物',
            '打车': '交通',
            '地铁': '交通',
            '公交': '交通',
            '电影': '娱乐',
            '游戏': '娱乐',
            '房租': '居住',
            '水电': '居住',
            '药': '医疗',
            '书': '教育'
        }
    
    def parse_transaction(self, text: str) -> Dict:
        """
        解析交易信息
        
        Args:
            text: 用户输入的自然语言
            
        Returns:
            包含交易信息的字典
        """
        result = {
            'is_transaction': False,
            'type': None,  # 'expense' or 'income'
            'amount': None,
            'category': None,
            'description': None,
            'platform': None,
            'date': datetime.now().date()
        }
        
        # 检查是否是查询语句（包含"多少"通常是查询）
        if '多少' in text:
            return result
        
        # 检查是否是交易记录
        is_expense = any(keyword in text for keyword in self.expense_keywords)
        is_income = any(keyword in text for keyword in self.income_keywords)
        
        if not (is_expense or is_income):
            return result
        
        result['is_transaction'] = True
        result['type'] = 'expense' if is_expense else 'income'
        
        # 提取金额
        amount_match = re.search(r'(\d+\.?\d*)\s*元', text)
        if amount_match:
            result['amount'] = float(amount_match.group(1))
        
        # 提取平台
        for platform, category in self.platform_keywords.items():
            if platform in text:
                result['platform'] = platform
                if not result['category']:
                    result['category'] = category
                break
        
        # 提取商品/服务类型
        for item, category in self.item_category_map.items():
            if item in text:
                result['category'] = category
                if not result['description']:
                    result['description'] = item
                break
        
        # 提取描述（剩余文本）
        if not result['description']:
            # 移除金额和平台信息
            desc = re.sub(r'\d+\.?\d*\s*元', '', text)
            for platform in self.platform_keywords.keys():
                desc = re.sub(platform, '', desc)
            for keyword in self.expense_keywords + self.income_keywords:
                desc = re.sub(keyword, '', desc)
            result['description'] = desc.strip()
        
        return result
    
    def create_transaction(self, user_id: int, transaction_data: Dict) -> Tuple[bool, str]:
        """
        创建交易记录
        
        Args:
            user_id: 用户 ID
            transaction_data: 交易数据
            
        Returns:
            (成功标志，消息)
        """
        if not transaction_data.get('is_transaction'):
            return False, "无法识别交易信息"
        
        if not transaction_data.get('amount'):
            return False, "未找到金额信息"
        
        # 查找或创建分类
        category_name = transaction_data.get('category', '其他支出' if transaction_data['type'] == 'expense' else '其他收入')
        category = Category.query.filter_by(
            name=category_name,
            type=transaction_data['type'],
            user_id=None  # 系统分类
        ).first()
        
        if not category:
            # 使用默认分类
            category = Category.query.filter_by(
                type=transaction_data['type'],
                user_id=None
            ).first()
        
        # 创建交易记录
        transaction = Transaction(
            user_id=user_id,
            type=transaction_data['type'],
            amount=transaction_data['amount'],
            category_id=category.id if category else 1,
            date=transaction_data.get('date', datetime.now().date()),
            description=transaction_data.get('description', '')
        )
        
        db.session.add(transaction)
        db.session.commit()
        
        return True, f"已记录{transaction_data['type'] == 'expense' and '支出' or '收入'}¥{transaction_data['amount']:.2f}"
    
    def get_summary(self, user_id: int) -> Dict:
        """获取用户财务摘要"""
        now = datetime.now()
        month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        
        # 查询本月收支
        income = db.session.query(
            db.func.sum(Transaction.amount)
        ).filter(
            Transaction.user_id == user_id,
            Transaction.type == 'income',
            Transaction.date >= month_start
        ).scalar() or 0
        
        expense = db.session.query(
            db.func.sum(Transaction.amount)
        ).filter(
            Transaction.user_id == user_id,
            Transaction.type == 'expense',
            Transaction.date >= month_start
        ).scalar() or 0
        
        balance = income - expense
        
        return {
            'income': float(income),
            'expense': float(expense),
            'balance': float(balance),
            'is_negative': balance < 0
        }
    
    def generate_advice(self, summary: Dict) -> str:
        """生成财务建议"""
        advices = []
        
        if summary['is_negative']:
            advices.append("⚠️ 你本月的支出已经超过了收入。建议留意一下后续的消费，或者考虑是否有其他收入来源。")
        
        if summary['expense'] > 0:
            advices.append(f"💡 如果这是本月的日常开销，可以开始为相关类别做个简单预算。")
        
        if summary['income'] == 0 and summary['expense'] > 0:
            advices.append("📊 本月暂无收入记录，建议记录一下工资或其他收入。")
        
        if not advices:
            advices.append("✅ 财务状况良好，继续保持！")
        
        return " ".join(advices)
