"""
多厂商 LLM 服务接口
支持 DeepSeek、百度文心、阿里通义、讯飞星火等
"""
import os
import json
import requests
from typing import Dict, List, Optional


class LLMConfig:
    """LLM 配置类"""
    
    # 支持的 LLM 厂商配置
    PROVIDERS = {
        'deepseek': {
            'name': 'DeepSeek',
            'default_model': 'deepseek-chat',
            'default_base_url': 'https://api.deepseek.com/v1',
            'models': ['deepseek-chat', 'deepseek-coder'],
            'price': '¥0.004/千 tokens'
        },
        'baidu': {
            'name': '百度文心一言',
            'default_model': 'ernie-bot-turbo',
            'default_base_url': 'https://aip.baidubce.com/rpc/2.0/ai_custom/v1',
            'models': ['ernie-bot-turbo', 'ernie-bot', 'ernie-bot-4'],
            'price': '¥0.008/千 tokens'
        },
        'ali': {
            'name': '阿里通义千问',
            'default_model': 'qwen-turbo',
            'default_base_url': 'https://dashscope.aliyuncs.com/api/v1',
            'models': ['qwen-turbo', 'qwen-plus', 'qwen-max'],
            'price': '¥0.008/千 tokens'
        },
        'xinghuo': {
            'name': '讯飞星火',
            'default_model': 'generalv3',
            'default_base_url': 'https://spark-api-open.xf-yun.com/v1',
            'models': ['generalv3', 'generalv3.5', 'generalv4'],
            'price': '¥0.005/千 tokens'
        },
        'zhipu': {
            'name': '智谱 AI',
            'default_model': 'chatglm_pro',
            'default_base_url': 'https://open.bigmodel.cn/api/paas/v4',
            'models': ['chatglm_pro', 'chatglm_std', 'chatglm_lite'],
            'price': '¥0.005/千 tokens'
        }
    }


class LLMService:
    """多厂商 LLM 服务"""
    
    def __init__(self, provider: str = 'deepseek', api_key: str = None, 
                 base_url: str = None, model: str = None):
        """
        初始化 LLM 服务
        
        Args:
            provider: 厂商名称 (deepseek/baidu/ali/xinghuo/zhipu)
            api_key: API 密钥
            base_url: API 基础 URL
            model: 模型名称
        """
        self.provider = provider
        self.config = LLMConfig.PROVIDERS.get(provider, LLMConfig.PROVIDERS['deepseek'])
        
        # 从环境变量或参数获取配置
        self.api_key = api_key or os.environ.get(f'{provider.upper()}_API_KEY', '')
        self.base_url = base_url or os.environ.get(f'{provider.upper()}_BASE_URL', 
                         self.config['default_base_url'])
        self.model = model or os.environ.get(f'{provider.upper()}_MODEL', 
                   self.config['default_model'])
        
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
        发送对话请求
        
        Args:
            message: 用户消息
            context: 上下文信息
            history: 对话历史
            
        Returns:
            包含回复的字典
        """
        if not self.api_key:
            return {
                'success': False,
                'message': f'未配置 {self.config["name"]} API 密钥',
                'answer': f'抱歉，{self.config["name"]} 服务还未配置好。请联系管理员设置 API 密钥。'
            }
        
        # 构建消息
        messages = [
            {'role': 'system', 'content': self.system_prompt}
        ]
        
        if context:
            messages.append({
                'role': 'system',
                'content': f'用户财务数据：\n{context}'
            })
        
        if history:
            messages.extend(history[-10:])
        
        messages.append({'role': 'user', 'content': message})
        
        # 根据不同厂商调用 API
        try:
            if self.provider == 'deepseek':
                return self._chat_deepseek(messages)
            elif self.provider == 'baidu':
                return self._chat_baidu(messages)
            elif self.provider == 'ali':
                return self._chat_ali(messages)
            elif self.provider == 'xinghuo':
                return self._chat_xinghuo(messages)
            elif self.provider == 'zhipu':
                return self._chat_zhipu(messages)
            else:
                return self._chat_deepseek(messages)  # 默认使用 DeepSeek
                
        except Exception as e:
            return {
                'success': False,
                'message': f'请求错误：{str(e)}',
                'answer': '抱歉，AI 服务出现错误，请稍后再试。'
            }
    
    def _chat_deepseek(self, messages: List[Dict]) -> Dict:
        """DeepSeek API"""
        try:
            response = requests.post(
                f'{self.base_url}/chat/completions',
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
                return {
                    'success': True,
                    'answer': data['choices'][0]['message']['content'],
                    'model': self.model,
                    'provider': self.provider,
                    'usage': data.get('usage', {}),
                    'tokens': data['usage'].get('total_tokens', 0)
                }
            else:
                error = response.json()
                return {
                    'success': False,
                    'message': f'API 错误：{response.status_code}',
                    'answer': f'抱歉，AI 服务错误：{error.get("error", {}).get("message", "未知错误")}'
                }
        except requests.exceptions.Timeout:
            return {
                'success': False,
                'message': '请求超时',
                'answer': '抱歉，AI 服务响应超时，请稍后再试。'
            }
        except Exception as e:
            return {
                'success': False,
                'message': str(e),
                'answer': '抱歉，出现了一些问题，请稍后再试。'
            }
    
    def _chat_baidu(self, messages: List[Dict]) -> Dict:
        """百度文心一言 API"""
        # 文心一言使用不同的格式
        last_message = messages[-1]['content']
        
        try:
            # 获取 access_token
            token_url = f'https://aip.baidubce.com/oauth/2.0/token?grant_type=client_credentials&client_id={self.api_key}&client_secret={os.environ.get("BAIDU_SECRET_KEY", "")}'
            token_resp = requests.post(token_url, timeout=10)
            access_token = token_resp.json().get('access_token', '')
            
            response = requests.post(
                f'https://aip.baidubce.com/rpc/2.0/ai_custom/v1/wenxinworkshop/chat/ernie-bot-turbo?access_token={access_token}',
                headers={'Content-Type': 'application/json'},
                json={
                    'messages': messages,
                    'max_output_tokens': 500
                },
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                return {
                    'success': True,
                    'answer': data.get('result', ''),
                    'model': self.model,
                    'provider': self.provider
                }
            else:
                return {
                    'success': False,
                    'message': '百度 API 错误',
                    'answer': '抱歉，百度服务暂时不可用'
                }
        except Exception as e:
            return {
                'success': False,
                'message': str(e),
                'answer': '抱歉，百度服务出现错误'
            }
    
    def _chat_ali(self, messages: List[Dict]) -> Dict:
        """阿里通义千问 API"""
        try:
            response = requests.post(
                f'{self.base_url}/services/aigc/text-generation/generation',
                headers={
                    'Authorization': f'Bearer {self.api_key}',
                    'Content-Type': 'application/json'
                },
                json={
                    'model': self.model,
                    'input': {'messages': messages},
                    'parameters': {
                        'max_tokens': 500,
                        'temperature': 0.7
                    }
                },
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                return {
                    'success': True,
                    'answer': data.get('output', {}).get('text', ''),
                    'model': self.model,
                    'provider': self.provider
                }
            else:
                return {
                    'success': False,
                    'message': '阿里 API 错误',
                    'answer': '抱歉，阿里服务暂时不可用'
                }
        except Exception as e:
            return {
                'success': False,
                'message': str(e),
                'answer': '抱歉，阿里服务出现错误'
            }
    
    def _chat_xinghuo(self, messages: List[Dict]) -> Dict:
        """讯飞星火 API"""
        # 简化实现，实际需要根据讯飞文档调整
        return self._chat_deepseek(messages)
    
    def _chat_zhipu(self, messages: List[Dict]) -> Dict:
        """智谱 AI API"""
        try:
            response = requests.post(
                f'{self.base_url}/chat/completions',
                headers={
                    'Authorization': f'Bearer {self.api_key}',
                    'Content-Type': 'application/json'
                },
                json={
                    'model': self.model,
                    'messages': messages,
                    'max_tokens': 500
                },
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                return {
                    'success': True,
                    'answer': data['choices'][0]['message']['content'],
                    'model': self.model,
                    'provider': self.provider
                }
            else:
                return {
                    'success': False,
                    'message': '智谱 API 错误',
                    'answer': '抱歉，智谱服务暂时不可用'
                }
        except Exception as e:
            return {
                'success': False,
                'message': str(e),
                'answer': '抱歉，智谱服务出现错误'
            }
    
    def test_connection(self) -> Dict:
        """测试连接"""
        result = self.chat("你好")
        return {
            'success': result['success'],
            'provider': self.config['name'],
            'model': self.model,
            'message': '连接成功' if result['success'] else result.get('message', '连接失败')
        }


# 全局服务实例
_llm_service = None


def get_llm_service(provider: str = None, api_key: str = None, 
                    base_url: str = None, model: str = None) -> LLMService:
    """获取 LLM 服务实例"""
    global _llm_service
    
    if provider:
        _llm_service = LLMService(provider, api_key, base_url, model)
    
    if not _llm_service:
        # 默认使用 DeepSeek
        _llm_service = LLMService('deepseek')
    
    return _llm_service


def list_providers() -> Dict:
    """列出所有支持的厂商"""
    return LLMConfig.PROVIDERS
