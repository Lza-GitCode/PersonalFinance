"""
验证码工具模块
"""
import random
import time
from datetime import datetime, timedelta
from typing import Dict, Optional


class VerificationCodeManager:
    """验证码管理器"""
    
    # 验证码存储（内存存储，生产环境建议使用 Redis）
    _codes: Dict[str, dict] = {}
    
    # 验证码配置
    CODE_LENGTH = 6  # 验证码长度
    EXPIRE_MINUTES = 5  # 有效期（分钟）
    MAX_ATTEMPTS = 3  # 最大验证次数
    COOLDOWN_SECONDS = 60  # 发送冷却时间（秒）
    
    @classmethod
    def generate_code(cls) -> str:
        """生成随机验证码"""
        return ''.join(random.choices('0123456789', k=cls.CODE_LENGTH))
    
    @classmethod
    def send_code(cls, phone: str) -> dict:
        """
        发送验证码
        
        Args:
            phone: 手机号
            
        Returns:
            dict: {'success': bool, 'message': str}
        """
        # 验证手机号格式
        if not phone.startswith('1') or len(phone) != 11 or not phone.isdigit():
            return {'success': False, 'message': '请输入有效的 11 位手机号码'}
        
        # 检查冷却时间
        if phone in cls._codes:
            last_sent = cls._codes[phone].get('last_sent', 0)
            if time.time() - last_sent < cls.COOLDOWN_SECONDS:
                remaining = int(cls.COOLDOWN_SECONDS - (time.time() - last_sent))
                return {'success': False, 'message': f'请等待{remaining}秒后再获取'}
        
        # 生成验证码
        code = cls.generate_code()
        
        # 存储验证码
        cls._codes[phone] = {
            'code': code,
            'created_at': datetime.now(),
            'expires_at': datetime.now() + timedelta(minutes=cls.EXPIRE_MINUTES),
            'attempts': 0,
            'last_sent': time.time()
        }
        
        # 实际项目中应调用短信服务发送
        # 这里打印到日志供测试使用
        print(f"[短信验证码] 手机号：{phone}, 验证码：{code}, 有效期：{cls.EXPIRE_MINUTES}分钟")
        
        return {
            'success': True, 
            'message': f'验证码已发送（测试环境请查看控制台日志）',
            'test_code': code  # 测试用，生产环境应移除
        }
    
    @classmethod
    def verify_code(cls, phone: str, code: str) -> dict:
        """
        验证验证码
        
        Args:
            phone: 手机号
            code: 验证码
            
        Returns:
            dict: {'success': bool, 'message': str}
        """
        if phone not in cls._codes:
            return {'success': False, 'message': '请先获取验证码'}
        
        code_info = cls._codes[phone]
        
        # 检查验证次数
        if code_info.get('attempts', 0) >= cls.MAX_ATTEMPTS:
            del cls._codes[phone]
            return {'success': False, 'message': '验证次数过多，请重新获取验证码'}
        
        # 检查有效期
        if datetime.now() > code_info['expires_at']:
            del cls._codes[phone]
            return {'success': False, 'message': '验证码已过期，请重新获取'}
        
        # 验证验证码
        if code != code_info['code']:
            code_info['attempts'] = code_info.get('attempts', 0) + 1
            remaining = cls.MAX_ATTEMPTS - code_info['attempts']
            if remaining > 0:
                return {'success': False, 'message': f'验证码错误，还剩{remaining}次机会'}
            else:
                del cls._codes[phone]
                return {'success': False, 'message': '验证次数已用尽，请重新获取验证码'}
        
        # 验证成功，清除验证码
        del cls._codes[phone]
        return {'success': True, 'message': '验证成功'}
    
    @classmethod
    def clear_expired(cls):
        """清除过期的验证码"""
        now = datetime.now()
        expired_phones = [
            phone for phone, info in cls._codes.items()
            if now > info['expires_at']
        ]
        for phone in expired_phones:
            del cls._codes[phone]


# 全局实例
code_manager = VerificationCodeManager()


def get_code_manager():
    """获取验证码管理器实例"""
    return code_manager
