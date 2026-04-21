"""
DeepSeek 大模型服务接口
"""
import os
import json
import requests
from typing import Dict, List, Optional


class DeepSeekService:
    """DeepSeek AI 服务"""
    
    def __init__(self, api_key: str = None):
        """
        初始化 DeepSeek 服务
        
        Args:
            api_key: DeepSeek API 密钥，如不传则从环境变量读取
        """
        self.api_key = api_key or os.environ.get('DEEPSEEK_API_KEY', '')
        self.base_url = 'https://api.deepseek.com'
        self.model = 'deepseek-chat'  # 或 'deepseek-coder'
        
        # 系统提示词
        self.system_prompt = """你是一个专业的智能财务助手，帮助用户管理个人财务。

你的能力包括：
1. 查询用户的收入、支出、结余情况
2. 分析消费习惯和趋势
3. 提供预算建议和理财建议
4. 回答财务相关问题

回答要求：
- 简洁明了，避免冗长
- 数据准确，基于用户实际财务数据
- 建议实用，符合用户实际情况
- 语气友好，像朋友一样交流
- 如果不知道或无法确定，诚实告知用户"""
    
    def chat(self, message: str, context: str = None, history: List[Dict] = None) -> Dict:
        """
        发送对话请求到 DeepSeek
        
        Args:
            message: 用户消息
            context: 上下文信息（财务数据等）
            history: 对话历史
            
        Returns:
            包含回复的字典
        """
        if not self.api_key:
            return {
                'success': False,
                'message': '未配置 DeepSeek API 密钥',
                'answer': '抱歉，我还没有配置好 AI 服务。请联系管理员设置 DeepSeek API 密钥。'
            }
        
        # 构建消息列表
        messages = [
            {'role': 'system', 'content': self.system_prompt}
        ]
        
        # 添加上下文（如果有）
        if context:
            messages.append({
                'role': 'system',
                'content': f'用户财务数据上下文：\n{context}'
            })
        
        # 添加对话历史（如果有）
        if history:
            messages.extend(history[-10:])  # 只保留最近 10 轮对话
        
        # 添加用户消息
        messages.append({'role': 'user', 'content': message})
        
        try:
            response = requests.post(
                f'{self.base_url}/v1/chat/completions',
                headers={
                    'Authorization': f'Bearer {self.api_key}',
                    'Content-Type': 'application/json'
                },
                json={
                    'model': self.model,
                    'messages': messages,
                    'max_tokens': 500,
                    'temperature': 0.7,
                    'stream': False
                },
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                answer = data['choices'][0]['message']['content']
                
                return {
                    'success': True,
                    'answer': answer,
                    'model': self.model,
                    'usage': data.get('usage', {}),
                    'tokens': data['usage'].get('total_tokens', 0)
                }
            else:
                error_data = response.json()
                return {
                    'success': False,
                    'message': f'API 错误：{response.status_code}',
                    'answer': f'抱歉，AI 服务出现错误：{error_data.get("error", {}).get("message", "未知错误")}'
                }
                
        except requests.exceptions.Timeout:
            return {
                'success': False,
                'message': '请求超时',
                'answer': '抱歉，AI 服务响应超时，请稍后再试。'
            }
        except requests.exceptions.RequestException as e:
            return {
                'success': False,
                'message': f'网络错误：{str(e)}',
                'answer': '抱歉，网络连接出现问题，请稍后再试。'
            }
        except Exception as e:
            return {
                'success': False,
                'message': f'未知错误：{str(e)}',
                'answer': '抱歉，出现了一些问题，请稍后再试。'
            }
    
    def analyze_financial(self, financial_data: Dict, question: str) -> Dict:
        """
        分析财务数据
        
        Args:
            financial_data: 财务数据字典
            question: 用户问题
            
        Returns:
            分析结果
        """
        # 格式化财务数据
        context = self._format_financial_data(financial_data)
        
        # 构建问题
        message = f"""基于以下财务数据，请回答用户的问题：

用户问题：{question}

请给出详细、实用的回答。"""
        
        return self.chat(message, context)
    
    def _format_financial_data(self, data: Dict) -> str:
        """格式化财务数据为文本"""
        lines = []
        
        if 'monthly_summary' in data:
            summary = data['monthly_summary']
            lines.append(f"本月收入：¥{summary.get('income', 0):.2f}")
            lines.append(f"本月支出：¥{summary.get('expense', 0):.2f}")
            lines.append(f"本月结余：¥{summary.get('balance', 0):.2f}")
        
        if 'categories' in data:
            lines.append("\n分类支出：")
            for cat in data['categories'][:5]:
                lines.append(f"  - {cat['name']}: ¥{cat['total']:.2f} ({cat['percentage']}%)")
        
        if 'trend' in data:
            lines.append(f"\n支出趋势：{data['trend']}")
        
        return '\n'.join(lines)


# 全局实例
deepseek_service = DeepSeekService()


def get_deepseek_service(api_key: str = None) -> DeepSeekService:
    """获取 DeepSeek 服务实例"""
    if api_key:
        return DeepSeekService(api_key)
    return deepseek_service
