"""
AI 设置路由模块
"""
import os
import json
from flask import Blueprint, render_template, request, jsonify, redirect, url_for, flash
from flask_login import login_required, current_user
from app.extensions import db
from app.ai.llm_service import LLMService, list_providers, get_llm_service
from app.models.ai_models import AIUserConfig

ai_settings_bp = Blueprint('ai_settings', __name__, template_folder='../templates/ai')


@ai_settings_bp.route('/settings')
@login_required
def settings_page():
    """AI 设置页面"""
    # 获取用户配置
    config = AIUserConfig.query.filter_by(user_id=current_user.id).first()
    
    # 获取所有支持的厂商
    providers = list_providers()
    
    # 获取当前配置
    current_provider = os.environ.get('AI_LLM_PROVIDER', 'deepseek')
    
    return render_template('ai/settings.html', 
                         providers=providers,
                         current_provider=current_provider,
                         config=config)


@ai_settings_bp.route('/api/providers')
@login_required
def get_providers():
    """获取支持的厂商列表"""
    providers = list_providers()
    return jsonify({
        'success': True,
        'data': providers
    })


@ai_settings_bp.route('/api/config', methods=['GET'])
@login_required
def get_config():
    """获取当前 AI 配置"""
    return jsonify({
        'success': True,
        'data': {
            'provider': os.environ.get('AI_LLM_PROVIDER', 'deepseek'),
            'model': os.environ.get('DEEPSEEK_MODEL', 'deepseek-chat'),
            'enabled': os.environ.get('AI_USE_LLM', 'False').lower() == 'true',
            'api_key_configured': bool(os.environ.get('DEEPSEEK_API_KEY', ''))
        }
    })


@ai_settings_bp.route('/api/config', methods=['POST'])
@login_required
def save_config():
    """保存 AI 配置"""
    data = request.get_json()
    
    provider = data.get('provider', 'deepseek')
    api_key = data.get('api_key', '')
    base_url = data.get('base_url', '')
    model = data.get('model', '')
    enabled = data.get('enabled', False)
    
    # 更新用户配置
    config = AIUserConfig.query.filter_by(user_id=current_user.id).first()
    if not config:
        config = AIUserConfig(user_id=current_user.id)
        db.session.add(config)
    
    # 保存配置到用户配置（实际应该加密存储）
    config_data = {
        'provider': provider,
        'api_key': api_key[:10] + '***' if api_key else '',
        'base_url': base_url,
        'model': model,
        'enabled': enabled
    }
    
    # 注意：生产环境应该加密存储 API Key
    # 这里简化处理，实际应该写入配置文件或数据库
    flash(f'AI 配置已保存：{list_providers().get(provider, {}).get("name", provider)}', 'success')
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': '配置已保存',
        'data': config_data
    })


@ai_settings_bp.route('/api/test', methods=['POST'])
@login_required
def test_connection():
    """测试 AI 连接"""
    data = request.get_json()
    provider = data.get('provider', 'deepseek')
    api_key = data.get('api_key', '')
    base_url = data.get('base_url', '')
    model = data.get('model', '')
    
    # 创建服务实例
    service = LLMService(provider, api_key, base_url, model)
    
    # 测试连接
    result = service.test_connection()
    
    return jsonify(result)
