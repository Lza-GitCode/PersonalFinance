"""
AI 财务助手引擎 - 核心处理模块
支持本地规则引擎 + DeepSeek 大模型混合方案
"""
import re
import json
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from flask import current_app


class AIEngine:
    """AI 财务助手引擎 - 混合模式"""
    
    def __init__(self, use_llm: bool = True):
        self.nlp = NLPProcessor()
        self.analyzer = FinancialAnalyzer()
        self.templates = ResponseTemplates()
        
        # DeepSeek 服务（默认启用）
        self.use_llm = use_llm
        if use_llm:
            try:
                from app.ai.llm_service import get_llm_service
                # 使用默认配置（DeepSeek）- 使用提供的 API Key
                self.deepseek = get_llm_service(
                    provider='deepseek',
                    api_key='sk-75989079678b4b758430da0c08e42066',
                    base_url='https://api.deepseek.com/v1',
                    model='deepseek-chat'
                )
                print("[OK] DeepSeek 服务初始化成功")
            except Exception as e:
                print(f"[ERROR] DeepSeek 服务初始化失败：{e}")
                self.deepseek = None
                self.use_llm = False
        else:
            self.deepseek = None
        
        # 意图规则库
        self.intent_rules = self._load_intent_rules()
        
    def process(self, message: str, user_id: int, session_id: str = None) -> Dict:
        """处理用户消息"""
        start_time = time.time()

        # 1. 文本预处理
        cleaned_text = self.nlp.clean_text(message)
        print(f"[DEBUG] 原始消息: {repr(message)}")
        print(f"[DEBUG] 清理后: {repr(cleaned_text)}")

        # 2. 意图识别
        intent, entities = self._recognize_intent(cleaned_text)
        print(f"[DEBUG] 识别意图: {intent}, 实体: {entities}")

        # 3. 首先检查是否是智能记账（无论是否启用 LLM）
        from app.ai.smart_record import SmartRecordProcessor
        record_processor = SmartRecordProcessor()
        transaction_data = record_processor.parse_transaction(message)
        
        if transaction_data['is_transaction']:
            # 是交易记录，直接处理
            success, msg = record_processor.create_transaction(user_id, transaction_data)
            
            if success:
                # 获取最新财务摘要
                summary = record_processor.get_summary(user_id)
                advice = record_processor.generate_advice(summary)
                
                answer = f"""{msg}

**更新后的本月财务情况：**
* **本月收入：** ¥{summary['income']:.2f}
* **本月支出：** ¥{summary['expense']:.2f}
* **本月结余：** **{'-¥' if summary['balance'] < 0 else '¥'}{abs(summary['balance']):.2f}** {f"(支出已超过收入)" if summary['is_negative'] else ""}

**小提醒：**
{advice}"""
                
                return {
                    'answer': answer,
                    'intent': 'smart_record',
                    'entities': transaction_data,
                    'response_time': int((time.time() - start_time) * 1000),
                    'timestamp': datetime.utcnow().isoformat()
                }

        # 4. 根据意图处理
        if intent == 'unknown' and self.use_llm and self.deepseek:
            # 未知意图且启用了 LLM，使用 DeepSeek 处理
            return self._process_with_llm(message, user_id, start_time)
        elif intent == 'unknown':
            # 未知意图且未启用 LLM，使用通用回复
            answer = self.templates.get_fallback_response(message)
            result = {
                'answer': answer,
                'intent': 'unknown',
                'entities': {},
                'response_time': int((time.time() - start_time) * 1000),
                'timestamp': datetime.utcnow().isoformat()
            }
        else:
            # 已知意图，执行相应处理
            answer, data = self._handle_intent(intent, entities, user_id)
            result = {
                'answer': answer,
                'intent': intent,
                'entities': entities,
                'response_time': int((time.time() - start_time) * 1000),
                'timestamp': datetime.utcnow().isoformat()
            }
        
        return result
    
    def _process_with_llm(self, message: str, user_id: int, start_time: float) -> Dict:
        """使用 LLM 处理未知意图"""
        # 首先尝试智能记账
        from app.ai.smart_record import SmartRecordProcessor
        
        record_processor = SmartRecordProcessor()
        transaction_data = record_processor.parse_transaction(message)
        
        if transaction_data['is_transaction']:
            # 是交易记录，直接处理
            success, msg = record_processor.create_transaction(user_id, transaction_data)
            
            if success:
                # 获取最新财务摘要
                summary = record_processor.get_summary(user_id)
                advice = record_processor.generate_advice(summary)
                
                answer = f"""{msg}

**更新后的本月财务情况：**
* **本月收入：** ¥{summary['income']:.2f}
* **本月支出：** ¥{summary['expense']:.2f}
* **本月结余：** **{'-¥' if summary['balance'] < 0 else '¥'}{abs(summary['balance']):.2f}** {f"(支出已超过收入)" if summary['is_negative'] else ""}

**小提醒：**
{advice}"""
                
                return {
                    'answer': answer,
                    'intent': 'smart_record',
                    'entities': transaction_data,
                    'response_time': int((time.time() - start_time) * 1000),
                    'timestamp': datetime.utcnow().isoformat()
                }
        
        # 不是交易记录，使用 LLM 处理
        # 获取用户财务数据作为上下文
        try:
            financial_data = self._get_user_financial_data(user_id)
        except Exception:
            financial_data = {}

        # 调用 DeepSeek
        result = self.deepseek.chat(message, self._format_context(financial_data))
        
        if result['success']:
            return {
                'answer': result['answer'],
                'intent': 'llm_chat',
                'entities': {},
                'response_time': int((time.time() - start_time) * 1000),
                'timestamp': datetime.utcnow().isoformat(),
                'model': result.get('model', 'deepseek'),
                'tokens': result.get('tokens', 0)
            }
        else:
            return {
                'answer': result.get('answer', '抱歉，我还没有学会这个问题。'),
                'intent': 'unknown',
                'entities': {},
                'response_time': int((time.time() - start_time) * 1000),
                'timestamp': datetime.utcnow().isoformat()
            }
    
    def _get_user_financial_data(self, user_id: int) -> Dict:
        """获取用户财务数据"""
        now = datetime.utcnow()
        month_start = now.replace(day=1)
        
        return {
            'monthly_summary': self.analyzer.get_balance_summary(user_id, (month_start, now)),
            'categories': self.analyzer.get_category_breakdown(user_id, (month_start, now)).get('categories', [])
        }
    
    def _format_context(self, financial_data: Dict) -> str:
        """格式化上下文数据"""
        if not financial_data:
            return ''
        
        lines = ['用户财务数据：']
        
        if 'monthly_summary' in financial_data:
            s = financial_data['monthly_summary']
            lines.append(f"本月收入：¥{s.get('income', 0):.2f}")
            lines.append(f"本月支出：¥{s.get('expense', 0):.2f}")
            lines.append(f"本月结余：¥{s.get('balance', 0):.2f}")
        
        if 'categories' in financial_data:
            lines.append('\n分类支出前 5：')
            for cat in financial_data['categories'][:5]:
                lines.append(f"  - {cat['name']}: ¥{cat['total']:.2f} ({cat['percentage']}%)")
        
        return '\n'.join(lines)
    
    def _recognize_intent(self, text: str) -> Tuple[str, Dict]:
        """
        识别用户意图
        
        Args:
            text: 清理后的文本
            
        Returns:
            (意图类型，实体字典)
        """
        entities = {}
        
        for intent, rules in self.intent_rules.items():
            for pattern in rules['patterns']:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    # 提取实体
                    entities = self._extract_entities(text, rules.get('entities', {}))
                    return intent, entities
        
        return 'unknown', entities
    
    def _extract_entities(self, text: str, entity_rules: Dict) -> Dict:
        """
        提取实体
        
        Args:
            text: 文本
            entity_rules: 实体规则
            
        Returns:
            实体字典
        """
        entities = {}
        
        for entity_type, patterns in entity_rules.items():
            for pattern in patterns:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    entities[entity_type] = match.group()
                    break
        
        # 提取时间实体
        time_entity = self.nlp.extract_time_entity(text)
        if time_entity:
            entities['time'] = time_entity
        
        return entities
    
    def _handle_intent(self, intent: str, entities: Dict, user_id: int) -> Tuple[str, Dict]:
        """
        处理识别的意图
        
        Args:
            intent: 意图类型
            entities: 实体字典
            user_id: 用户 ID
            
        Returns:
            (回复文本，数据字典)
        """
        handlers = {
            'query_expense': self._handle_query_expense,
            'query_income': self._handle_query_income,
            'query_balance': self._handle_query_balance,
            'query_category': self._handle_query_category,
            'compare_expense': self._handle_compare_expense,
            'budget_advice': self._handle_budget_advice,
            'greeting': self._handle_greeting,
        }
        
        handler = handlers.get(intent, self._handle_unknown)
        return handler(entities, user_id)
    
    def _handle_query_expense(self, entities: Dict, user_id: int) -> Tuple[str, Dict]:
        """处理查询支出"""
        time_range = self.nlp.parse_time_range(entities.get('time', '这个月'))
        
        # 获取支出数据
        expense_data = self.analyzer.get_expense_summary(user_id, time_range)
        
        # 生成回复
        answer = self.templates.format_expense_response(expense_data, entities)
        
        return answer, expense_data
    
    def _handle_query_income(self, entities: Dict, user_id: int) -> Tuple[str, Dict]:
        """处理查询收入"""
        time_range = self.nlp.parse_time_range(entities.get('time', '这个月'))
        
        income_data = self.analyzer.get_income_summary(user_id, time_range)
        answer = self.templates.format_income_response(income_data, entities)
        
        return answer, income_data
    
    def _handle_query_balance(self, entities: Dict, user_id: int) -> Tuple[str, Dict]:
        """处理查询结余"""
        time_range = self.nlp.parse_time_range(entities.get('time', '这个月'))
        
        balance_data = self.analyzer.get_balance_summary(user_id, time_range)
        answer = self.templates.format_balance_response(balance_data, entities)
        
        return answer, balance_data
    
    def _handle_query_category(self, entities: Dict, user_id: int) -> Tuple[str, Dict]:
        """处理查询分类统计"""
        time_range = self.nlp.parse_time_range(entities.get('time', '这个月'))
        category = entities.get('category')
        
        category_data = self.analyzer.get_category_breakdown(user_id, time_range, category)
        answer = self.templates.format_category_response(category_data, entities)
        
        return answer, category_data
    
    def _handle_compare_expense(self, entities: Dict, user_id: int) -> Tuple[str, Dict]:
        """处理对比查询"""
        compare_data = self.analyzer.compare_periods(user_id, entities)
        answer = self.templates.format_compare_response(compare_data, entities)
        
        return answer, compare_data
    
    def _handle_budget_advice(self, entities: Dict, user_id: int) -> Tuple[str, Dict]:
        """处理预算建议"""
        advice_data = self.analyzer.get_budget_advice(user_id)
        answer = self.templates.format_budget_advice(advice_data)
        
        return answer, advice_data
    
    def _handle_greeting(self, entities: Dict, user_id: int) -> Tuple[str, Dict]:
        """处理问候"""
        answer = self.templates.get_greeting()
        return answer, {}
    
    def _handle_unknown(self, entities: Dict, user_id: int) -> Tuple[str, Dict]:
        """处理未知意图"""
        answer = "抱歉，我还没有学会这个问题。您可以问我：\n- 我这个月花了多少钱？\n- 我的收入是多少？\n- 餐饮支出了多少？"
        return answer, {}
    
    def _load_intent_rules(self) -> Dict:
        """加载意图规则"""
        return {
            'greeting': {
                'patterns': [r'^ (你好 | 您好 | hello|hi|嗨)', r'^早 (上 | 安)?', r'^晚上好'],
            },
            'query_expense': {
                'patterns': [
                    r'花了多少钱？?', r'支出多少？?', r'用了多少钱？?',
                    r'消费.*多少', r'花费.*多少', r'本月.*支出',
                    r'这个月.*花', r'本月.*花', r'上月.*花'
                ],
                'entities': {
                    'time': [r'这个月 | 本月 | 当月', r'上个月 | 上月', r'今年 | 本年度', r'本周'],
                    'category': [r'餐饮 | 吃饭 | 外卖', r'购物 | 买东西', r'交通 | 出行 | 打车',
                               r'娱乐 | 电影 | 游戏', r'居住 | 房租 | 房贷', r'医疗 | 看病'],
                }
            },
            'query_income': {
                'patterns': [
                    r'收入多少？?', r'赚了多少钱？?', r'工资多少？?',
                    r'本月.*收入', r'这个月.*赚'
                ],
                'entities': {
                    'time': [r'这个月 | 本月', r'上个月 | 上月', r'今年 | 本年度'],
                }
            },
            'query_balance': {
                'patterns': [
                    r'还剩多少钱？?', r'结余多少？?', r'存款多少？?',
                    r'本月.*结余', r'这个月.*剩'
                ],
                'entities': {
                    'time': [r'这个月 | 本月', r'上个月 | 上月'],
                }
            },
            'query_category': {
                'patterns': [
                    r'餐饮.*多少', r'购物.*多少', r'交通.*多少',
                    r'娱乐.*多少', r'在.*上.*花了多少'
                ],
                'entities': {
                    'category': [r'餐饮 | 吃饭 | 外卖', r'购物 | 买东西', r'交通 | 出行',
                               r'娱乐 | 电影', r'居住 | 房租', r'医疗 | 看病',
                               r'教育 | 学习', r'通讯 | 话费'],
                }
            },
            'compare_expense': {
                'patterns': [
                    r'比.*多.*少', r'和.*相比', r'.*对比.*',
                    r'这个月.*上个月.*多', r'本月.*上月.*多'
                ],
                'entities': {
                    'time': [r'这个月 | 本月', r'上个月 | 上月'],
                }
            },
            'budget_advice': {
                'patterns': [
                    r'预算.*建议', r'怎么.*省钱', r'如何.*理财',
                    r'支出.*高', r'花费.*多'
                ],
            },
        }


class NLPProcessor:
    """NLP 处理器"""
    
    def clean_text(self, text: str) -> str:
        """清理文本"""
        # 去除多余空格
        text = re.sub(r'\s+', ' ', text).strip()
        # 保留中文、英文、数字、常见标点和空白字符
        text = re.sub(r'[^\u4e00-\u9fff\u3000-\u303f\uff00-\uffefa-zA-Z0-9\s？！。，、；：！？,.!?;:]', '', text)
        return text
    
    def extract_time_entity(self, text: str) -> Optional[str]:
        """提取时间实体"""
        time_patterns = [
            r'这个月 | 本月 | 当月',
            r'上个月 | 上月',
            r'下个月 | 下月',
            r'今年 | 本年度 | 今年',
            r'去年 | 上年度',
            r'本周 | 这个星期',
            r'上周 | 上个星期',
            r'今天 | 今日',
            r'昨天 | 昨日',
        ]
        
        for pattern in time_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group()
        
        return None
    
    def parse_time_range(self, time_str: str) -> Tuple[datetime, datetime]:
        """
        解析时间范围
        
        Returns:
            (开始日期，结束日期)
        """
        now = datetime.utcnow()
        
        if time_str in ['这个月', '本月', '当月']:
            start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            end = now
        elif time_str in ['上个月', '上月']:
            if now.month == 1:
                start = now.replace(year=now.year-1, month=12, day=1)
            else:
                start = now.replace(month=now.month-1, day=1)
            end = start.replace(day=28) + timedelta(days=4)
            end = end.replace(day=1) - timedelta(days=1)
        elif time_str in ['今年', '本年度']:
            start = now.replace(month=1, day=1)
            end = now
        elif time_str in ['本周', '这个星期']:
            start = now - timedelta(days=now.weekday())
            end = now
        elif time_str in ['今天', '今日']:
            start = now.replace(hour=0, minute=0, second=0, microsecond=0)
            end = now
        elif time_str in ['昨天', '昨日']:
            yesterday = now - timedelta(days=1)
            start = yesterday.replace(hour=0, minute=0, second=0, microsecond=0)
            end = yesterday.replace(hour=23, minute=59, second=59)
        else:
            # 默认返回本月
            start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            end = now
        
        return (start, end)


class FinancialAnalyzer:
    """财务分析器"""
    
    def __init__(self):
        pass
    
    def get_expense_summary(self, user_id: int, time_range: Tuple) -> Dict:
        """获取支出汇总"""
        from app.models.transaction import Transaction
        from app.extensions import db
        from sqlalchemy import func
        
        start, end = time_range
        
        result = db.session.query(
            func.sum(Transaction.amount).label('total'),
            func.count(Transaction.id).label('count')
        ).filter(
            Transaction.user_id == user_id,
            Transaction.type == 'expense',
            Transaction.date >= start.date(),
            Transaction.date <= end.date()
        ).first()
        
        return {
            'total': float(result.total) if result.total else 0,
            'count': result.count or 0,
            'start': start.strftime('%Y-%m-%d'),
            'end': end.strftime('%Y-%m-%d')
        }
    
    def get_income_summary(self, user_id: int, time_range: Tuple) -> Dict:
        """获取收入汇总"""
        from app.models.transaction import Transaction
        from app.extensions import db
        from sqlalchemy import func
        
        start, end = time_range
        
        result = db.session.query(
            func.sum(Transaction.amount).label('total'),
            func.count(Transaction.id).label('count')
        ).filter(
            Transaction.user_id == user_id,
            Transaction.type == 'income',
            Transaction.date >= start.date(),
            Transaction.date <= end.date()
        ).first()
        
        return {
            'total': float(result.total) if result.total else 0,
            'count': result.count or 0,
            'start': start.strftime('%Y-%m-%d'),
            'end': end.strftime('%Y-%m-%d')
        }
    
    def get_balance_summary(self, user_id: int, time_range: Tuple) -> Dict:
        """获取结余汇总"""
        income = self.get_income_summary(user_id, time_range)
        expense = self.get_expense_summary(user_id, time_range)
        
        return {
            'income': income['total'],
            'expense': expense['total'],
            'balance': income['total'] - expense['total'],
            'start': income['start'],
            'end': income['end']
        }
    
    def get_category_breakdown(self, user_id: int, time_range: Tuple, category: str = None) -> Dict:
        """获取分类统计"""
        from app.models.transaction import Transaction
        from app.models.category import Category
        from app.extensions import db
        from sqlalchemy import func
        
        start, end = time_range
        
        query = db.session.query(
            Category.name,
            Category.icon,
            Category.color,
            func.sum(Transaction.amount).label('total'),
            func.count(Transaction.id).label('count')
        ).join(
            Category, Transaction.category_id == Category.id
        ).filter(
            Transaction.user_id == user_id,
            Transaction.type == 'expense',
            Transaction.date >= start.date(),
            Transaction.date <= end.date()
        ).group_by(Category.id)
        
        if category:
            query = query.filter(Category.name.like(f'%{category}%'))
        
        results = query.all()
        
        categories = []
        total = 0
        for r in results:
            categories.append({
                'name': r.name,
                'icon': r.icon,
                'color': r.color,
                'total': float(r.total),
                'count': r.count
            })
            total += float(r.total)
        
        # 计算占比
        for cat in categories:
            cat['percentage'] = round(cat['total'] / total * 100, 1) if total > 0 else 0
        
        # 按金额排序
        categories.sort(key=lambda x: x['total'], reverse=True)
        
        return {
            'categories': categories,
            'total': total,
            'start': start.strftime('%Y-%m-%d'),
            'end': end.strftime('%Y-%m-%d')
        }
    
    def compare_periods(self, user_id: int, entities: Dict) -> Dict:
        """对比两个时期"""
        from datetime import timedelta
        
        now = datetime.utcnow()
        
        # 本月
        this_month_start = now.replace(day=1)
        this_month_expense = self.get_expense_summary(user_id, (this_month_start, now))
        
        # 上月
        last_month_end = this_month_start - timedelta(days=1)
        last_month_start = last_month_end.replace(day=1)
        last_month_expense = self.get_expense_summary(user_id, (last_month_start, last_month_end))
        
        # 计算变化
        if last_month_expense['total'] > 0:
            change = (this_month_expense['total'] - last_month_expense['total']) / last_month_expense['total'] * 100
        else:
            change = 0
        
        return {
            'this_month': this_month_expense,
            'last_month': last_month_expense,
            'change': round(change, 1),
            'trend': 'increase' if change > 0 else 'decrease' if change < 0 else 'stable'
        }
    
    def get_budget_advice(self, user_id: int) -> Dict:
        """获取预算建议"""
        from app.models.transaction import Transaction
        from app.models.category import Category
        from app.extensions import db
        from sqlalchemy import func
        
        # 获取过去 3 个月的平均支出
        three_months_ago = datetime.utcnow() - timedelta(days=90)
        
        results = db.session.query(
            Category.name,
            func.avg(Transaction.amount).label('avg'),
            func.sum(Transaction.amount).label('total')
        ).join(
            Category, Transaction.category_id == Category.id
        ).filter(
            Transaction.user_id == user_id,
            Transaction.type == 'expense',
            Transaction.date >= three_months_ago
        ).group_by(Category.id).all()
        
        suggestions = []
        for r in results:
            if r.total and r.total > 1000:  # 只对大额支出给建议
                suggestions.append({
                    'category': r.name,
                    'avg_monthly': round(r.total / 3, 0),
                    'suggestion': f"建议设置{r.name}预算为¥{round(r.total / 3, 0)}"
                })
        
        return {
            'suggestions': suggestions,
            'based_on': '过去 3 个月数据'
        }


class ResponseTemplates:
    """回复模板"""
    
    def format_expense_response(self, data: Dict, entities: Dict) -> str:
        """格式化支出回复"""
        time_str = entities.get('time', '这个月')
        category = entities.get('category')
        
        if category:
            return f"您{time_str}在{category}上共支出 {data['total']:.2f}元，共{data['count']}笔交易。"
        else:
            comparison = ""
            if data.get('vs_last_period'):
                if data['vs_last_period'] > 0:
                    comparison = f"比上期增加了{data['vs_last_period']:.1f}%。"
                elif data['vs_last_period'] < 0:
                    comparison = f"比上期减少了{abs(data['vs_last_period']):.1f}%。"
                else:
                    comparison = "与上期基本持平。"
            
            return f"您{time_str}共支出 {data['total']:.2f}元，共{data['count']}笔交易。{comparison}"
    
    def format_income_response(self, data: Dict, entities: Dict) -> str:
        """格式化收入回复"""
        time_str = entities.get('time', '这个月')
        return f"您{time_str}共收入 {data['total']:.2f}元，共{data['count']}笔收入。"
    
    def format_balance_response(self, data: Dict, entities: Dict) -> str:
        """格式化结余回复"""
        time_str = entities.get('time', '这个月')
        status = "盈余" if data['balance'] >= 0 else "超支"
        return f"您{time_str}结余 {data['balance']:.2f}元（收入{data['income']:.2f}元 - 支出{data['expense']:.2f}元），{status}。"
    
    def format_category_response(self, data: Dict, entities: Dict) -> str:
        """格式化分类回复"""
        time_str = entities.get('time', '这个月')
        
        if not data['categories']:
            return f"您{time_str}暂无相关分类的消费记录。"
        
        lines = [f"您{time_str}的分类支出："]
        for cat in data['categories'][:5]:  # 只显示前 5
            lines.append(f"  • {cat['name']}: ¥{cat['total']:.2f} ({cat['percentage']}%)")
        
        return "\n".join(lines)
    
    def format_compare_response(self, data: Dict, entities: Dict) -> str:
        """格式化对比回复"""
        trend_text = "增加" if data['trend'] == 'increase' else "减少" if data['trend'] == 'decrease' else "持平"
        return (f"本月支出 ¥{data['this_month']['total']:.2f}，"
                f"上月支出 ¥{data['last_month']['total']:.2f}，"
                f"{trend_text}{abs(data['change']):.1f}%。")
    
    def format_budget_advice(self, data: Dict) -> str:
        """格式化预算建议"""
        if not data['suggestions']:
            return "根据您的消费习惯，目前预算设置合理。"
        
        lines = ["💡 预算建议："]
        for sug in data['suggestions'][:3]:
            lines.append(f"  • {sug['suggestion']}")
        
        return "\n".join(lines)
    
    def get_fallback_response(self, message: str) -> str:
        """获取默认回复"""
        fallbacks = [
            "抱歉，我还没有学会这个问题。您可以问我：\n- 我这个月花了多少钱？\n- 我的收入是多少？\n- 餐饮支出了多少？",
            "我还在学习中，暂时无法回答这个问题。试试问我关于收支的问题吧！",
            "这个问题有点难，我还需要学习。您可以问我：本月支出、收入情况、分类统计等。"
        ]
        import random
        return random.choice(fallbacks)
    
    def get_greeting(self) -> str:
        """获取问候语"""
        hour = datetime.utcnow().hour
        if hour < 12:
            return "早上好！我是您的智能财务助手，有什么可以帮您？"
        elif hour < 18:
            return "下午好！我是您的智能财务助手，有什么可以帮您？"
        else:
            return "晚上好！我是您的智能财务助手，有什么可以帮您？"
