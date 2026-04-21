# 个人财务管理系统

一个基于 Flask + SQLAlchemy + Bootstrap 的个人财务管理系统，帮助您轻松管理收支、分类统计、分析财务状况。

## 快速启动

### Windows 用户
双击运行 `start.bat` 或执行：
```batch
cd E:\Project_Soft\Kiro\Project_Manager_System\PersonalFinance
start.bat
```

### 访问地址
- **URL**: http://localhost:5000
- **测试账户**: admin / 123456

## 功能特点

### 核心功能
- **用户认证**: 注册、登录、密码加密、个人资料管理
- **收支管理**: 添加、编辑、删除、查询收支记录
- **分类管理**: 自定义收支分类，支持系统预设分类
- **统计分析**: 可视化图表展示收支趋势和分类占比
- **预算管理**: 设置月度/年度预算，超预算预警
- **账单提醒**: 设置定期账单提醒，支持多种频率
- **数据导出**: 支持导出 Excel 和 CSV 格式

### 技术特性
- 响应式设计，支持桌面和移动设备
- 使用 Chart.js 进行数据可视化
- RESTful API 设计
- 安全的密码存储（PBKDF2 算法）
- CSRF 保护
- SQLAlchemy ORM 数据访问

## 系统要求

- Python 3.8+
- pip 包管理器

## 安装步骤

### 1. 克隆或下载项目

```bash
cd PersonalFinance
```

### 2. 创建虚拟环境（推荐）

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

### 4. 配置环境变量

复制 `.env.example` 为 `.env`：

```bash
cp .env.example .env
```

编辑 `.env` 文件，设置必要的环境变量：

```env
FLASK_APP=app
FLASK_ENV=development
SECRET_KEY=your-secret-key-change-in-production
SQLALCHEMY_DATABASE_URI=sqlite:///finance.db
```

### 5. 运行应用

```bash
python run.py
```

应用将在 `http://localhost:5000` 启动。

## 项目结构

```
PersonalFinance/
├── app/
│   ├── __init__.py          # 应用工厂
│   ├── config.py            # 配置类
│   ├── extensions.py        # 扩展初始化
│   ├── models/              # 数据模型
│   │   ├── user.py          # 用户模型
│   │   ├── category.py      # 分类模型
│   │   ├── transaction.py   # 交易模型
│   │   ├── budget.py        # 预算模型
│   │   └── reminder.py      # 提醒模型
│   ├── forms/               # WTForms 表单
│   ├── routes/              # 路由蓝图
│   │   ├── auth.py          # 认证路由
│   │   ├── main.py          # 主页面路由
│   │   ├── transactions.py  # 交易路由
│   │   ├── categories.py    # 分类路由
│   │   ├── budgets.py       # 预算路由
│   │   ├── reminders.py     # 提醒路由
│   │   ├── reports.py       # 报表路由
│   │   └── api.py           # API 路由
│   ├── templates/           # Jinja2 模板
│   ├── static/              # 静态资源
│   │   ├── css/
│   │   └── js/
│   └── utils/               # 工具函数
├── migrations/              # 数据库迁移
├── tests/                   # 测试文件
├── docs/                    # 文档
├── requirements.txt         # 依赖列表
├── run.py                   # 启动脚本
└── README.md
```

## 主要页面

| 页面 | 路由 | 描述 |
|------|------|------|
| 登录 | `/auth/login` | 用户登录 |
| 注册 | `/auth/register` | 用户注册 |
| 仪表盘 | `/dashboard` | 财务概览 |
| 收支管理 | `/transactions` | 交易记录管理 |
| 分类管理 | `/categories` | 分类设置 |
| 预算管理 | `/budgets` | 预算设置 |
| 账单提醒 | `/reminders` | 账单提醒 |
| 统计报表 | `/reports` | 统计分析 |

## API 接口

系统提供 RESTful API 接口：

| 方法 | 路径 | 描述 |
|------|------|------|
| GET | `/api/transactions` | 获取交易列表 |
| GET | `/api/categories` | 获取分类列表 |
| GET | `/api/budgets` | 获取预算列表 |
| GET | `/api/reminders` | 获取提醒列表 |
| GET | `/api/reports/summary` | 获取汇总报告 |
| GET | `/api/reports/trend` | 获取趋势数据 |
| GET | `/api/export/csv` | 导出 CSV |
| GET | `/api/export/excel` | 导出 Excel |

## 数据库模型

### User (用户)
- id, username, email, password_hash, created_at, last_login, is_active

### UserProfile (用户资料)
- id, user_id, avatar, phone, currency, timezone

### Category (分类)
- id, user_id, name, type, icon, color, is_system

### Transaction (交易)
- id, user_id, amount, type, category_id, date, description, created_at

### Budget (预算)
- id, user_id, category_id, amount, period, year, month, created_at

### BillReminder (账单提醒)
- id, user_id, name, amount, category_id, frequency, day_of_month, next_due_date, is_active

## 开发指南

### 添加新功能

1. 在 `app/models/` 创建数据模型
2. 在 `app/forms/` 创建表单类
3. 在 `app/routes/` 创建路由蓝图
4. 在 `app/templates/` 创建模板文件
5. 在 `app/static/` 添加静态资源
6. 更新 `app/__init__.py` 注册蓝图

### 数据库迁移

使用 Flask-Migrate 进行数据库迁移：

```bash
# 初始化迁移（仅首次）
flask db init

# 创建迁移
flask db migrate -m "描述"

# 应用迁移
flask db upgrade
```

## 测试

运行测试：

```bash
pytest tests/
```

## 安全建议

1. **生产环境**：
   - 修改 `SECRET_KEY` 为强随机字符串
   - 使用 PostgreSQL 或 MySQL 数据库
   - 启用 HTTPS
   - 配置正确的邮件服务器

2. **用户密码**：
   - 使用 PBKDF2-SHA256 算法加密
   - 最小长度 6 位

3. **会话安全**：
   - 启用 CSRF 保护
   - 设置合理的会话超时时间

## 常见问题

### Q: 如何重置数据库？
A: 删除 `finance.db` 文件，重新启动应用会自动创建新数据库。

### Q: 如何添加管理员账户？
A: 当前版本所有用户权限相同。可通过修改 `User` 模型添加角色字段。

### Q: 如何修改系统分类？
A: 编辑 `app/models/category.py` 中的 `SYSTEM_CATEGORIES` 字典。

## 更新日志

### v1.0.0
- 初始版本发布
- 用户认证系统
- 收支记录管理
- 分类管理
- 预算管理
- 账单提醒
- 统计报表
- 数据导出

## 许可证

MIT License

## 联系方式

如有问题或建议，请提交 Issue。
