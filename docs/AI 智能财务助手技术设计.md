# AI 智能财务助手 - 技术设计文档

## 目录

1. [系统架构](#1-系统架构)
2. [模块设计](#2-模块设计)
3. [数据库设计](#3-数据库设计)
4. [API 设计](#4-api 设计)
5. [AI 服务集成](#5-ai 服务集成)
6. [安全设计](#6-安全设计)

---

## 1. 系统架构

### 1.1 整体架构图

```
┌─────────────────────────────────────────────────────────────┐
│                      表现层 (Presentation Layer)             │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │ Web 聊天界面 │  │ 语音输入    │  │ 结果可视化  │         │
│  └─────────────┘  └─────────────┘  └─────────────┘         │
└─────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────┐
│                      业务层 (Business Layer)                 │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │ AI 路由     │  │ 对话管理    │  │ 数据分析    │         │
│  │ /ai/chat   │  │ /ai/session│  │ /ai/analyze│         │
│  └─────────────┘  └─────────────┘  └─────────────┘         │
└─────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────┐
│                      AI 服务层 (AI Service Layer)            │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │ NLP 处理器   │  │ 规则引擎    │  │ 外部 AI API │         │
│  │ (本地)      │  │ (本地)      │  │ (可选)      │         │
│  └─────────────┘  └─────────────┘  └─────────────┘         │
└─────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────┐
│                      数据层 (Data Layer)                     │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │ 用户数据    │  │ 交易数据    │  │ 对话记录    │         │
│  └─────────────┘  └─────────────┘  └─────────────┘         │
└─────────────────────────────────────────────────────────────┘
```

### 1.2 技术栈

| 层次 | 技术 | 说明 |
|------|------|------|
| 前端 | HTML5 + Bootstrap 5 + JavaScript | 聊天界面、语音输入 |
| 后端 | Flask + SQLAlchemy | Web 框架、ORM |
| AI 处理 | 规则引擎 + 模板匹配 | 本地 NLP 处理 |
| 数据存储 | SQLite + Redis(可选) | 数据持久化、缓存 |
| 外部 API | 可选接入 | 大模型服务 |

---

## 2. 模块设计

### 2.1 模块划分

```
app/
├── ai/
│   ├── __init__.py          # AI 模块初始化
│   ├── routes.py            # AI 路由
│   ├── engine.py            # AI 引擎核心
│   ├── nlp.py               # NLP 处理
│   ├── analyzer.py          # 财务分析
│   ├── templates.py         # 回复模板
│   └── utils.py             # 工具函数
├── models/
│   └── ai_models.py         # AI 相关数据模型
├── templates/
│   └── ai/
│       ├── chat.html        # 聊天界面
│       └── analysis.html    # 分析报告
└── static/
    └── js/
        └── ai_chat.js       # 聊天前端逻辑
```

### 2.2 AI 引擎架构

```python
┌─────────────────────────────────────┐
│         AI 财务助手引擎              │
├─────────────────────────────────────┤
│  1. 输入预处理                       │
│     - 文本清洗                       │
│     - 分词                           │
│     - 意图识别                       │
├─────────────────────────────────────┤
│  2. 规则匹配引擎                     │
│     - 关键词匹配                     │
│     - 模板匹配                       │
│     - 实体抽取                       │
├─────────────────────────────────────┤
│  3. 数据查询引擎                     │
│     - 数据库查询                     │
│     - 数据聚合                       │
│     - 数据对比                       │
├─────────────────────────────────────┤
│  4. 分析引擎                         │
│     - 趋势分析                       │
│     - 分类统计                       │
│     - 异常检测                       │
├─────────────────────────────────────┤
│  5. 回复生成                         │
│     - 模板填充                       │
│     - 数据格式化                     │
│     - 建议生成                       │
└─────────────────────────────────────┘
```

---

## 3. 数据库设计

### 3.1 新增数据表

```sql
-- AI 对话记录表
CREATE TABLE ai_conversation (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    session_id VARCHAR(100),
    question TEXT NOT NULL,
    answer TEXT NOT NULL,
    intent VARCHAR(50),           -- 意图类型
    entities TEXT,                -- 提取的实体 (JSON)
    response_time INTEGER,        -- 响应时间 (ms)
    feedback INTEGER,             -- 用户反馈 1-5
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES user(id)
);

-- AI 用户配置表
CREATE TABLE ai_user_config (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER UNIQUE NOT NULL,
    enabled BOOLEAN DEFAULT TRUE,
    preferred_language VARCHAR(10) DEFAULT 'zh',
    notification_enabled BOOLEAN DEFAULT TRUE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES user(id)
);

-- 财务预警配置表
CREATE TABLE ai_alert_config (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    alert_type VARCHAR(50) NOT NULL,  -- budget/expense/income
    condition_type VARCHAR(20),       -- greater/less/equal
    threshold DECIMAL(12,2),
    category_id INTEGER,
    is_enabled BOOLEAN DEFAULT TRUE,
    notify_method VARCHAR(20) DEFAULT 'app',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES user(id),
    FOREIGN KEY (category_id) REFERENCES category(id)
);

-- 智能推荐表
CREATE TABLE ai_recommendation (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    rec_type VARCHAR(50) NOT NULL,    -- budget/save/invest
    title VARCHAR(200),
    content TEXT,
    priority INTEGER DEFAULT 5,
    is_read BOOLEAN DEFAULT FALSE,
    expires_at DATETIME,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES user(id)
);

-- 创建索引
CREATE INDEX idx_conversation_user ON ai_conversation(user_id, created_at);
CREATE INDEX idx_conversation_session ON ai_conversation(session_id);
CREATE INDEX idx_alert_user ON ai_alert_config(user_id, is_enabled);
CREATE INDEX idx_recommendation_user ON ai_recommendation(user_id, is_read);
```

### 3.2 SQLAlchemy 模型

```python
class AIConversation(db.Model):
    """AI 对话记录"""
    __tablename__ = 'ai_conversation'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    session_id = db.Column(db.String(100), nullable=True, index=True)
    question = db.Column(db.Text, nullable=False)
    answer = db.Column(db.Text, nullable=False)
    intent = db.Column(db.String(50), nullable=True)
    entities = db.Column(db.Text, nullable=True)  # JSON 字符串
    response_time = db.Column(db.Integer, nullable=True)
    feedback = db.Column(db.Integer, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    user = db.relationship('User', backref='ai_conversations')


class AIUserConfig(db.Model):
    """AI 用户配置"""
    __tablename__ = 'ai_user_config'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), unique=True, nullable=False)
    enabled = db.Column(db.Boolean, default=True)
    preferred_language = db.Column(db.String(10), default='zh')
    notification_enabled = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    user = db.relationship('User', backref='ai_config')
```

---

## 4. API 设计

### 4.1 RESTful API

| 方法 | 路径 | 描述 | 认证 |
|------|------|------|------|
| POST | `/api/ai/chat` | 发送消息获取回复 | 是 |
| GET | `/api/ai/session` | 获取当前会话 | 是 |
| GET | `/api/ai/history` | 获取对话历史 | 是 |
| POST | `/api/ai/feedback` | 提交反馈 | 是 |
| GET | `/api/ai/analysis` | 获取财务分析 | 是 |
| GET | `/api/ai/recommendations` | 获取推荐列表 | 是 |
| POST | `/api/ai/alerts` | 设置预警 | 是 |
| GET | `/api/ai/alerts` | 获取预警列表 | 是 |

### 4.2 请求/响应示例

#### AI 对话请求

**请求：**
```http
POST /api/ai/chat
Content-Type: application/json

{
    "message": "我这个月花了多少钱？",
    "session_id": "abc123"
}
```

**响应：**
```json
{
    "success": true,
    "data": {
        "answer": "您本月 (3 月) 共支出 ¥8,560，共 45 笔交易。比上月增加了 12%。",
        "intent": "query_expense",
        "entities": {
            "time": "这个月",
            "type": "expense"
        },
        "data": {
            "total": 8560,
            "count": 45,
            "vs_last_month": 0.12
        },
        "suggestions": [
            "查看分类明细",
            "设置预算提醒"
        ]
    },
    "session_id": "abc123",
    "timestamp": 1711555200
}
```

---

## 5. AI 服务集成

### 5.1 本地规则引擎（第一阶段）

```python
# 意图识别规则
INTENT_RULES = {
    'query_expense': {
        'patterns': [
            r'花了多少钱？?',
            r'支出多少？?',
            r'用了多少钱？?',
            r'消费.*多少',
        ],
        'entities': {
            'time': [r'这个月 | 本月 | 当月', r'上个月 | 上月', r'今年 | 本年度'],
            'category': [r'餐饮 | 吃饭', r'购物 | 买东西', r'交通 | 出行'],
        }
    },
    'query_income': {
        'patterns': [
            r'收入多少？?',
            r'赚了多少钱？?',
            r'工资多少？?',
        ]
    },
    'query_balance': {
        'patterns': [
            r'还剩多少钱？?',
            r'结余多少？?',
            r'存款多少？?',
        ]
    },
    'compare': {
        'patterns': [
            r'比.*多.*少',
            r'和.*相比',
            r'.*对比.*',
        ]
    }
}

# 回复模板
RESPONSE_TEMPLATES = {
    'query_expense': {
        'template': '您{time}共支出 ¥{amount}，共{count}笔交易。{comparison}',
        'comparison': {
            'increase': '比上期增加了{percent}%',
            'decrease': '比上期减少了{percent}%',
            'stable': '与上期基本持平'
        }
    }
}
```

### 5.2 外部 AI API 集成（可选 - 第三阶段）

```python
class ExternalAIService:
    """外部 AI 服务接口"""
    
    def __init__(self, provider='openai'):
        self.provider = provider
        self.api_key = os.environ.get(f'{provider.upper()}_API_KEY')
    
    def chat(self, message, context=None):
        """发送对话请求"""
        if self.provider == 'openai':
            return self._chat_openai(message, context)
        elif self.provider == 'anthropic':
            return self._chat_anthropic(message, context)
        elif self.provider == 'baidu':
            return self._chat_baidu(message, context)
    
    def _chat_openai(self, message, context):
        """OpenAI GPT 接口"""
        import openai
        openai.api_key = self.api_key
        
        messages = [
            {"role": "system", "content": "你是一个专业的财务助手..."},
            {"role": "user", "content": message}
        ]
        
        if context:
            messages.insert(1, {"role": "system", "content": context})
        
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=messages,
            max_tokens=500
        )
        
        return response.choices[0].message.content
```

---

## 6. 安全设计

### 6.1 数据安全

| 措施 | 说明 |
|------|------|
| 数据脱敏 | 发送给外部 AI 的数据去除敏感信息 |
| 本地优先 | 简单查询本地处理，不发送外部 |
| 用户授权 | 使用外部 AI 需用户明确同意 |
| 加密存储 | 对话记录加密存储 |

### 6.2 访问控制

| 控制 | 说明 |
|------|------|
| 用户认证 | 所有 AI 接口需要登录 |
| 速率限制 | 限制单用户请求频率 |
| 配额管理 | 外部 API 调用配额限制 |
| 审计日志 | 记录所有 AI 交互 |

### 6.3 内容安全

| 措施 | 说明 |
|------|------|
| 输入过滤 | 过滤恶意输入 |
| 输出审核 | 审核 AI 生成内容 |
| 免责声明 | 明确 AI 建议仅供参考 |
| 人工审核 | 敏感内容人工审核 |

---

## 7. 实施路线图

### 阶段一：基础对话（当前）
- [x] 技术设计文档
- [ ] AI 模块基础架构
- [ ] 规则引擎
- [ ] 基础问答功能
- [ ] 聊天界面

### 阶段二：智能分析
- [ ] 财务分析引擎
- [ ] 数据可视化
- [ ] 报告生成
- [ ] 趋势预测

### 阶段三：高级功能
- [ ] 外部 AI 集成
- [ ] 语音交互
- [ ] 图像识别
- [ ] 个性化推荐

---

## 8. 性能指标

| 指标 | 目标 | 测量方式 |
|------|------|----------|
| 响应时间 | < 500ms (本地) | 服务器日志 |
| 响应时间 | < 3000ms (外部 API) | 服务器日志 |
| 意图识别准确率 | > 85% | 用户反馈 |
| 用户满意度 | > 4.0/5.0 | 评分系统 |
| 日活跃用户 | > 30% | 使用统计 |

---

**文档版本**: 1.0  
**创建日期**: 2026 年 3 月 27 日  
**作者**: AI 财务助手开发团队
