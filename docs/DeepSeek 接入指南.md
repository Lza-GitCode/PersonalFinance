# DeepSeek 大模型接入指南

## 一、DeepSeek 简介

DeepSeek（深度求索）是一款国产大语言模型，提供高性价比的 API 服务。

### 价格政策

| 模型 | 价格 | 免费额度 |
|------|------|----------|
| DeepSeek-V3 | ¥0.004/千 tokens | 新用户赠送 ¥10-20 元 |
| DeepSeek-R1 | ¥0.002/千 tokens | 新用户赠送 ¥10-20 元 |

**费用估算：**
- 每次对话约 500-1000 tokens
- ¥10 元可以用 2500-5000 次对话
- 个人使用基本免费

---

## 二、获取 API 密钥

### 步骤 1：注册账号

1. 访问 DeepSeek 官网：https://platform.deepseek.com/
2. 点击"注册"按钮
3. 使用手机号或邮箱注册

### 步骤 2：实名认证

1. 登录后进入控制台
2. 完成实名认证（需要手机号）
3. 新用户会获得免费额度

### 步骤 3：创建 API Key

1. 进入控制台 → API 密钥管理
2. 点击"创建新密钥"
3. 复制并保存 API Key（只显示一次）

**API Key 格式：**
```
sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

---

## 三、配置 DeepSeek

### 方法 1：环境变量（推荐）

编辑 `.env` 文件，添加：

```env
# DeepSeek AI 配置
DEEPSEEK_API_KEY=sk-your-api-key-here
DEEPSEEK_MODEL=deepseek-chat
```

### 方法 2：代码配置

在 `app/ai/routes.py` 中设置：

```python
# 启用 DeepSeek
ai_engine = AIEngine(use_llm=True)
```

---

## 四、启用 DeepSeek

### 修改 AI 路由

编辑 `app/ai/routes.py`：

```python
# AI 引擎实例 - 启用 DeepSeek
ai_engine = AIEngine(use_llm=True)
```

### 重启应用

```bash
# 停止应用
taskkill /F /IM python.exe

# 启动应用
cd E:\Project_Soft\Kiro\Project_Manager_System\PersonalFinance
venv\Scripts\activate
python run.py
```

---

## 五、测试 DeepSeek

### 测试简单问题

进入 AI 助手，发送：
```
你好，介绍一下你自己
```

### 测试财务分析

发送：
```
帮我分析一下我的消费习惯，有什么建议？
```

### 测试开放问题

发送：
```
如何合理规划每月预算？
```

---

## 六、混合模式说明

### 本地处理（免费、快速）

| 问题类型 | 示例 | 处理方式 |
|----------|------|----------|
| 支出查询 | "这个月花了多少钱？" | 本地规则引擎 |
| 收入查询 | "我的收入是多少？" | 本地规则引擎 |
| 分类统计 | "餐饮支出了多少？" | 本地规则引擎 |
| 对比分析 | "比上月支出多了吗？" | 本地规则引擎 |

### LLM 处理（付费、智能）

| 问题类型 | 示例 | 处理方式 |
|----------|------|----------|
| 理财建议 | "如何理财？" | DeepSeek |
| 消费分析 | "分析我的消费习惯" | DeepSeek |
| 开放对话 | "你觉得我该怎么省钱？" | DeepSeek |
| 复杂问题 | 其他无法识别的问题 | DeepSeek |

---

## 七、费用控制

### 查看用量

登录 DeepSeek 控制台 → 用量统计

### 设置限额

在 `.env` 中添加：

```env
# 每月预算限制（元）
DEEPSEEK_MONTHLY_LIMIT=10
```

### 优化建议

1. **简单问题本地处理** - 已实现
2. **缓存常见问题回复** - 可减少 50% 调用
3. **限制对话长度** - 控制 tokens 使用
4. **定期清理对话历史** - 减少上下文 tokens

---

## 八、常见问题

### Q: API Key 在哪里获取？
A: 登录 DeepSeek 控制台 → API 密钥管理 → 创建新密钥

### Q: 免费额度多久过期？
A: 新用户赠送的额度通常在 30-90 天内有效

### Q: 超出免费额度怎么办？
A: 需要充值，最低充值金额请咨询官网

### Q: 数据安全吗？
A: DeepSeek 是国内服务，数据存储在境内，但仍建议不发送敏感信息

### Q: 可以切换回纯本地模式吗？
A: 可以，修改 `use_llm=False` 即可

---

## 九、替代方案

如果 DeepSeek 不可用，可以考虑：

| 服务商 | 模型 | 价格 | 特点 |
|--------|------|------|------|
| 百度文心 | ERNIE-Bot | ¥0.008/千 tokens | 稳定可靠 |
| 阿里通义 | Qwen-Turbo | ¥0.008/千 tokens | 中文优秀 |
| 讯飞星火 | Spark | ¥0.005/千 tokens | 性价比高 |
| 智谱 AI | ChatGLM | ¥0.005/千 tokens | 开源模型 |

---

## 十、技术支持

遇到问题可以：

1. 查看 DeepSeek 官方文档：https://platform.deepseek.com/docs
2. 查看项目文档：`docs/AI 智能财务助手技术设计.md`
3. 联系项目管理员

---

**更新日期**: 2026 年 3 月 27 日
