"""
虹软人脸识别服务模块
"""
import os
import json
import base64
import requests
from typing import Dict, Optional, Tuple


class ArcSoftFaceService:
    """虹软人脸识别服务"""

    def __init__(self):
        # 从环境变量获取配置
        self.app_id = os.environ.get('ARCSOFT_APP_ID', '')
        self.sdk_key = os.environ.get('ARCSOFT_SDK_KEY', '')
        self.server_url = os.environ.get('ARCSOFT_SERVER_URL', 'https://api.arcsoft.com.cn')

        # 是否启用真实人脸识别
        self.enabled = bool(self.app_id and self.sdk_key)

    def detect_face(self, image_data: str) -> Dict:
        """
        检测人脸

        Args:
            image_data: base64 编码的图像数据

        Returns:
            {'success': bool, 'message': str, 'face_token': str}
        """
        if not self.enabled:
            return {
                'success': True,
                'message': '模拟模式：人脸检测成功',
                'face_token': f'mock_{hash(image_data)}',
                'is_mock': True
            }

        try:
            if ',' in image_data:
                image_data = image_data.split(',')[1]

            headers = {
                'Content-Type': 'application/json',
                'Authorization': f'Bearer {self.app_id}'
            }

            payload = {
                'app_id': self.app_id,
                'sdk_key': self.sdk_key,
                'image_base64': image_data,
                'action': 'face_detect'
            }

            response = requests.post(
                f'{self.server_url}/api/v1/face/detect',
                json=payload,
                headers=headers,
                timeout=10
            )
            result = response.json()

            if result.get('code') == 200 or result.get('success'):
                face_token = result.get('face_token', result.get('data', {}).get('face_token', ''))
                return {
                    'success': True,
                    'message': '人脸检测成功',
                    'face_token': face_token,
                    'is_mock': False
                }
            else:
                return {
                    'success': False,
                    'message': f'检测失败：{result.get("message", "未知错误")}',
                    'is_mock': False
                }

        except Exception as e:
            return {
                'success': False,
                'message': f'检测异常：{str(e)}',
                'is_mock': False
            }

    def verify_identity(self, image_data: str, stored_face_token: str) -> Dict:
        """
        验证身份（1:1 比对）
        """
        if not self.enabled:
            return {
                'success': True,
                'message': '模拟模式：身份验证通过',
                'verified': True,
                'is_mock': True
            }

        try:
            headers = {
                'Content-Type': 'application/json',
                'Authorization': f'Bearer {self.app_id}'
            }

            payload = {
                'app_id': self.app_id,
                'sdk_key': self.sdk_key,
                'image_base64': image_data.split(',')[1] if ',' in image_data else image_data,
                'face_token': stored_face_token,
                'action': 'verify'
            }

            response = requests.post(
                f'{self.server_url}/api/v1/face/verify',
                json=payload,
                headers=headers,
                timeout=10
            )
            result = response.json()

            if result.get('code') == 200 or result.get('success'):
                return {
                    'success': True,
                    'message': '验证通过',
                    'verified': result.get('verified', False),
                    'confidence': result.get('confidence', 0),
                    'is_mock': False
                }
            else:
                return {
                    'success': False,
                    'message': f'验证失败：{result.get("message", "未知错误")}',
                    'is_mock': False
                }

        except Exception as e:
            return {
                'success': False,
                'message': f'验证异常：{str(e)}',
                'is_mock': False
            }


_face_service = None


def get_face_service() -> ArcSoftFaceService:
    """获取人脸识别服务实例"""
    global _face_service
    if _face_service is None:
        _face_service = ArcSoftFaceService()
    return _face_service
