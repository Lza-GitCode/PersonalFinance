# 个人财务管理系统 - API 使用说明

## 目录

1. [API 概述](#1-api-概述)
2. [认证说明](#2-认证说明)
3. [交易记录 API](#3-交易记录-api)
4. [分类管理 API](#4-分类管理-api)
5. [预算管理 API](#5-预算管理-api)
6. [账单提醒 API](#6-账单提醒-api)
7. [统计报表 API](#7-统计报表-api)
8. [数据导出 API](#8-数据导出-api)
9. [错误处理](#9-错误处理)

---

## 1. API 概述

### 1.1 基础信息

- **基础 URL**: `http://localhost:5000/api`
- **数据格式**: JSON
- **字符编码**: UTF-8

### 1.2 API 版本

当前 API 版本：v1

### 1.3 请求格式

**请求头：**
```http
Content-Type: application/json
Accept: application/json
```

**请求方法：**

| 方法 | 说明 |
|------|------|
| GET | 获取资源 |
| POST | 创建资源 |
| PUT | 更新资源 |
| DELETE | 删除资源 |

### 1.4 响应格式

**成功响应：**
```json
{
    "status": "success",
    "data": { ... }
}
```

**错误响应：**
```json
{
    "status": "error",
    "message": "错误描述"
}
```

---

## 2. 认证说明

### 2.1 认证方式

API 使用基于会话的认证方式。调用 API 前需要先登录获取会话 Cookie。

### 2.2 登录获取会话

**请求：**
```http
POST /auth/login
Content-Type: application/x-www-form-urlencoded

username=admin&password=123456
```

**响应：**
- 成功：返回 302 重定向，设置会话 Cookie
- 失败：返回 401 状态码

### 2.3 使用会话调用 API

在后续请求中携带会话 Cookie：

```http
GET /api/transactions
Cookie: session=xxx...
```

---

## 3. 交易记录 API

### 3.1 获取交易列表

**请求：**
```http
GET /api/transactions
```

**查询参数：**

| 参数 | 类型 | 说明 | 默认值 |
|------|------|------|--------|
| page | int | 页码 | 1 |
| per_page | int | 每页数量 | 20 |
| type | string | 类型：income/expense | 全部 |
| category_id | int | 分类 ID | 全部 |

**响应示例：**
```json
{
    "items": [
        {
            "id": 1,
            "user_id": 1,
            "amount": 100.50,
            "type": "expense",
            "category_id": 1,
            "category_name": "餐饮",
            "date": "2026-03-27",
            "description": "午餐",
            "created_at": "2026-03-27 12:30:00"
        }
    ],
    "total": 50,
    "pages": 3,
    "current_page": 1
}
```

### 3.2 获取单个交易

**请求：**
```http
GET /api/transactions/<id>
```

**响应示例：**
```json
{
    "id": 1,
    "user_id": 1,
    "amount": 100.50,
    "type": "expense",
    "category_id": 1,
    "category_name": "餐饮",
    "date": "2026-03-27",
    "description": "午餐",
    "created_at": "2026-03-27 12:30:00"
}
```

### 3.3 创建交易

**请求：**
```http
POST /api/transactions
Content-Type: application/json

{
    "type": "expense",
    "amount": 100.50,
    "category_id": 1,
    "date": "2026-03-27",
    "description": "午餐"
}
```

**请求体参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| type | string | 是 | income 或 expense |
| amount | number | 是 | 金额，必须大于 0 |
| category_id | int | 是 | 分类 ID |
| date | string | 是 | 日期，格式：YYYY-MM-DD |
| description | string | 否 | 备注，最多 500 字符 |

**响应示例：**
```json
{
    "status": "success",
    "data": {
        "id": 2,
        "type": "expense",
        "amount": 100.50,
        ...
    }
}
```

### 3.4 更新交易

**请求：**
```http
PUT /api/transactions/<id>
Content-Type: application/json

{
    "amount": 150.00,
    "description": "晚餐"
}
```

**说明：**
- 只需提供要更新的字段
- 不能修改 user_id

### 3.5 删除交易

**请求：**
```http
DELETE /api/transactions/<id>
```

**响应：**
```json
{
    "status": "success",
    "message": "交易已删除"
}
```

---

## 4. 分类管理 API

### 4.1 获取分类列表

**请求：**
```http
GET /api/categories
```

**查询参数：**

| 参数 | 类型 | 说明 |
|------|------|------|
| type | string | 筛选类型：income/expense |

**响应示例：**
```json
[
    {
        "id": 1,
        "name": "餐饮",
        "type": "expense",
        "icon": "fa-utensils",
        "color": "#dc3545",
        "is_system": true
    },
    {
        "id": 2,
        "name": "工资",
        "type": "income",
        "icon": "fa-salary",
        "color": "#28a745",
        "is_system": true
    }
]
```

### 4.2 创建分类

**请求：**
```http
POST /api/categories
Content-Type: application/json

{
    "name": "外卖",
    "type": "expense",
    "icon": "fa-utensils",
    "color": "#dc3545"
}
```

**请求体参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| name | string | 是 | 分类名称，最多 50 字符 |
| type | string | 是 | income 或 expense |
| icon | string | 否 | Font Awesome 图标类名 |
| color | string | 否 | 颜色代码 |

### 4.3 更新分类

**请求：**
```http
PUT /api/categories/<id>
Content-Type: application/json

{
    "name": "外出就餐",
    "color": "#e74a3b"
}
```

**说明：**
- 系统预设分类不可修改
- 只能修改自己的分类

### 4.4 删除分类

**请求：**
```http
DELETE /api/categories/<id>
```

**说明：**
- 有交易使用的分类无法删除
- 系统预设分类不可删除

---

## 5. 预算管理 API

### 5.1 获取预算列表

**请求：**
```http
GET /api/budgets
```

**查询参数：**

| 参数 | 类型 | 说明 | 默认值 |
|------|------|------|--------|
| year | int | 年份 | 当前年 |
| month | int | 月份 | 当前月 |

**响应示例：**
```json
[
    {
        "id": 1,
        "user_id": 1,
        "category_id": 1,
        "category_name": "餐饮",
        "amount": 2000.00,
        "period": "monthly",
        "year": 2026,
        "month": 3,
        "spent": 1200.00,
        "remaining": 800.00,
        "usage_percent": 60.0,
        "is_exceeded": false
    }
]
```

### 5.2 创建预算

**请求：**
```http
POST /api/budgets
Content-Type: application/json

{
    "category_id": 1,
    "amount": 2000.00,
    "period": "monthly",
    "year": 2026,
    "month": 3
}
```

**请求体参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| category_id | int | 否 | 分类 ID，空表示总预算 |
| amount | number | 是 | 预算金额 |
| period | string | 是 | monthly 或 yearly |
| year | int | 是 | 年份 |
| month | int | 否 | 月份（月度预算必填） |

### 5.3 更新预算

**请求：**
```http
PUT /api/budgets/<id>
Content-Type: application/json

{
    "amount": 2500.00
}
```

### 5.4 删除预算

**请求：**
```http
DELETE /api/budgets/<id>
```

---

## 6. 账单提醒 API

### 6.1 获取提醒列表

**请求：**
```http
GET /api/reminders
```

**响应示例：**
```json
[
    {
        "id": 1,
        "user_id": 1,
        "name": "房租",
        "amount": 3000.00,
        "category_id": 5,
        "category_name": "居住",
        "frequency": "monthly",
        "frequency_label": "每月",
        "day_of_month": 1,
        "next_due_date": "2026-04-01",
        "last_paid_date": "2026-03-01",
        "is_active": true,
        "notify_days_before": 3,
        "is_due": false,
        "is_overdue": false,
        "days_until_due": 5
    }
]
```

### 6.2 创建提醒

**请求：**
```http
POST /api/reminders
Content-Type: application/json

{
    "name": "房租",
    "amount": 3000.00,
    "category_id": 5,
    "frequency": "monthly",
    "day_of_month": 1,
    "next_due_date": "2026-04-01",
    "notify_days_before": 3,
    "is_active": true
}
```

**请求体参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| name | string | 是 | 账单名称 |
| amount | number | 是 | 账单金额 |
| category_id | int | 是 | 分类 ID |
| frequency | string | 是 | daily/weekly/monthly/yearly/once |
| day_of_month | int | 否 | 每月日期（1-31） |
| next_due_date | string | 是 | 下次到期日 |
| notify_days_before | int | 否 | 提前通知天数 |
| is_active | boolean | 否 | 是否启用 |

### 6.3 更新提醒

**请求：**
```http
PUT /api/reminders/<id>
Content-Type: application/json

{
    "amount": 3200.00,
    "notify_days_before": 5
}
```

### 6.4 删除提醒

**请求：**
```http
DELETE /api/reminders/<id>
```

---

## 7. 统计报表 API

### 7.1 获取汇总报告

**请求：**
```http
GET /api/reports/summary?year=2026&month=3
```

**查询参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| year | int | 是 | 年份 |
| month | int | 是 | 月份 |

**响应示例：**
```json
{
    "year": 2026,
    "month": 3,
    "income": 5000.00,
    "expense": 3000.00,
    "balance": 2000.00
}
```

### 7.2 获取趋势数据

**请求：**
```http
GET /api/reports/trend?year=2026
```

**查询参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| year | int | 是 | 年份 |

**响应示例：**
```json
{
    "year": 2026,
    "expense": {
        "1": 2500.00,
        "2": 2800.00,
        "3": 3000.00,
        "4": 0,
        ...
    },
    "income": {
        "1": 5000.00,
        "2": 5000.00,
        "3": 5000.00,
        "4": 0,
        ...
    }
}
```

### 7.3 获取分类统计

**请求：**
```http
GET /api/reports/category?year=2026&month=3&type=expense
```

**查询参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| year | int | 是 | 年份 |
| month | int | 是 | 月份 |
| type | string | 否 | expense 或 income |

**响应示例：**
```json
[
    {
        "category_id": 1,
        "name": "餐饮",
        "icon": "fa-utensils",
        "color": "#dc3545",
        "total": 1200.00
    },
    {
        "category_id": 2,
        "name": "购物",
        "icon": "fa-shopping-cart",
        "color": "#fd7e14",
        "total": 800.00
    }
]
```

---

## 8. 数据导出 API

### 8.1 导出 CSV

**请求：**
```http
GET /api/export/csv?start_date=2026-01-01&end_date=2026-03-27
```

**查询参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| start_date | string | 否 | 开始日期 |
| end_date | string | 否 | 结束日期 |

**响应：**
- Content-Type: text/csv
- Content-Disposition: attachment; filename="transactions_20260327.csv"

### 8.2 导出 Excel

**请求：**
```http
GET /api/export/excel?start_date=2026-01-01&end_date=2026-03-27
```

**响应：**
- Content-Type: application/vnd.openxmlformats-officedocument.spreadsheetml.sheet
- Content-Disposition: attachment; filename="transactions_20260327.xlsx"

---

## 9. 错误处理

### 9.1 HTTP 状态码

| 状态码 | 说明 |
|--------|------|
| 200 | 成功 |
| 201 | 创建成功 |
| 400 | 请求参数错误 |
| 401 | 未授权，需要登录 |
| 403 | 禁止访问 |
| 404 | 资源不存在 |
| 500 | 服务器内部错误 |

### 9.2 错误响应格式

```json
{
    "status": "error",
    "message": "错误描述信息",
    "code": "错误代码"
}
```

### 9.3 常见错误

**未授权：**
```json
{
    "status": "error",
    "message": "请先登录以访问此资源"
}
```

**参数错误：**
```json
{
    "status": "error",
    "message": "金额必须大于 0",
    "field": "amount"
}
```

**资源不存在：**
```json
{
    "status": "error",
    "message": "交易记录不存在"
}
```

**权限不足：**
```json
{
    "status": "error",
    "message": "无权访问此资源"
}
```

---

## 附录：使用示例

### Python 示例

```python
import requests

# 创建会话
session = requests.Session()

# 登录
login_data = {'username': 'admin', 'password': '123456'}
session.post('http://localhost:5000/auth/login', data=login_data)

# 获取交易列表
response = session.get('http://localhost:5000/api/transactions')
transactions = response.json()
print(transactions)

# 创建交易
new_transaction = {
    'type': 'expense',
    'amount': 100.50,
    'category_id': 1,
    'date': '2026-03-27',
    'description': '测试交易'
}
response = session.post(
    'http://localhost:5000/api/transactions',
    json=new_transaction
)
print(response.json())

# 获取统计报告
response = session.get(
    'http://localhost:5000/api/reports/summary',
    params={'year': 2026, 'month': 3}
)
summary = response.json()
print(summary)
```

### JavaScript 示例

```javascript
// 使用 fetch API
async function callAPI() {
    // 登录
    await fetch('/auth/login', {
        method: 'POST',
        headers: {'Content-Type': 'application/x-www-form-urlencoded'},
        body: 'username=admin&password=123456',
        credentials: 'include'
    });

    // 获取交易列表
    const response = await fetch('/api/transactions', {
        credentials: 'include'
    });
    const data = await response.json();
    console.log(data);

    // 创建交易
    const newTransaction = {
        type: 'expense',
        amount: 100.50,
        category_id: 1,
        date: '2026-03-27',
        description: '测试交易'
    };
    
    const createResponse = await fetch('/api/transactions', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        credentials: 'include',
        body: JSON.stringify(newTransaction)
    });
    const result = await createResponse.json();
    console.log(result);
}

callAPI();
```

### cURL 示例

```bash
# 登录并保存 Cookie
curl -c cookies.txt -X POST \
  -d "username=admin&password=123456" \
  http://localhost:5000/auth/login

# 获取交易列表
curl -b cookies.txt \
  http://localhost:5000/api/transactions

# 创建交易
curl -b cookies.txt -X POST \
  -H "Content-Type: application/json" \
  -d '{"type":"expense","amount":100.50,"category_id":1,"date":"2026-03-27"}' \
  http://localhost:5000/api/transactions

# 导出 CSV
curl -b cookies.txt -o transactions.csv \
  "http://localhost:5000/api/export/csv?start_date=2026-01-01&end_date=2026-03-27"
```

---

## 版本信息

- **API 版本**：v1
- **文档版本**：1.0
- **更新日期**：2026 年 3 月 27 日
