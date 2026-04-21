"""
AI 财务助手路由模块
"""
import json
import os
from functools import wraps
from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from app.extensions import db
from app.ai.engine import AIEngine
from app.models.ai_models import AIConversation

# 创建蓝图
ai_bp = Blueprint('ai', __name__, template_folder='../templates/ai', url_prefix='/ai')

# AI 引擎实例 - 启用 DeepSeek LLM 大模型
ai_engine = AIEngine(use_llm=True)


def csrf_exempt(f):
    """CSRF 豁免装饰器"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        return f(*args, **kwargs)
    return decorated_function


@ai_bp.route('/chat')
@login_required
def chat_page():
    """AI 聊天页面"""
    return render_template('ai/chat.html')


@ai_bp.route('/test')
@login_required
def test_page():
    """AI 聊天测试页面"""
    return render_template('ai/test.html')


@ai_bp.route('/api/chat', methods=['POST'])
@login_required
@csrf_exempt
def chat():
    """AI 聊天 API"""
    # 支持 JSON 和表单
    if request.is_json:
        data = request.get_json(silent=True)
    else:
        data = request.form

    if not data:
        return jsonify({'success': False, 'message': '无效请求'}), 400

    message = data.get('message', '')
    session_id = data.get('session_id', '')

    if not message:
        return jsonify({'success': False, 'message': '消息不能为空'}), 400

    # 处理消息
    import time
    import sys
    start_time = time.time()

    # 调试信息 - 强制刷新输出
    print(f"[DEBUG] 输入消息: {repr(message)}", flush=True)
    print(f"[DEBUG] 用户ID: {current_user.id}", flush=True)
    sys.stdout.flush()
    
    result = ai_engine.process(message, current_user.id, session_id)
    
    print(f"[DEBUG] 意图: {result['intent']}", flush=True)
    sys.stdout.flush()

    response_time = int((time.time() - start_time) * 1000)

    # 保存对话记录（总是保存，包括软删除标记为 false）
    try:
        conversation = AIConversation(
            user_id=current_user.id,
            session_id=session_id,
            question=message,
            answer=result['answer'],
            intent=result['intent'],
            entities=json.dumps(result['entities'], ensure_ascii=False) if result.get('entities') else None,
            response_time=response_time,
            is_deleted=False  # 新对话默认不删除
        )
        db.session.add(conversation)
        db.session.commit()
    except Exception as e:
        # 保存失败不影响返回
        db.session.rollback()
        print(f"保存对话失败：{e}")

    return jsonify({
        'success': True,
        'data': result,
        'session_id': session_id or str(current_user.id)
    })


@ai_bp.route('/api/history', methods=['GET'])
@login_required
def get_history():
    """获取历史对话记录"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 50, type=int)
    
    # 查询未删除的对话记录
    conversations = AIConversation.query.filter_by(
        user_id=current_user.id,
        is_deleted=False
    ).order_by(
        AIConversation.created_at.asc()  # 按时间正序排列
    ).paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        'success': True,
        'data': [conv.to_dict() for conv in conversations.items],
        'total': conversations.total,
        'pages': conversations.pages,
        'current_page': page
    })


@ai_bp.route('/api/clear-history', methods=['POST'])
@login_required
@csrf_exempt
def clear_history():
    """清空对话历史（软删除）"""
    try:
        # 将所有对话标记为已删除
        AIConversation.query.filter_by(
            user_id=current_user.id,
            is_deleted=False
        ).update({'is_deleted': True})
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': '对话记录已清空'
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'清空失败：{str(e)}'
        }), 500


@ai_bp.route('/api/feedback', methods=['POST'])
@login_required
def submit_feedback():
    """提交反馈"""
    data = request.get_json()
    conversation_id = data.get('conversation_id')
    feedback = data.get('feedback', 5)  # 1-5 分
    
    if not conversation_id:
        return jsonify({'success': False, 'message': '缺少对话 ID'}), 400
    
    conversation = AIConversation.query.filter_by(
        id=conversation_id,
        user_id=current_user.id
    ).first()
    
    if not conversation:
        return jsonify({'success': False, 'message': '对话记录不存在'}), 404
    
    conversation.feedback = feedback
    db.session.commit()
    
    return jsonify({'success': True})


@ai_bp.route('/api/analysis')
@login_required
def get_analysis():
    """获取财务分析"""
    from app.ai.engine import FinancialAnalyzer
    from datetime import timedelta, datetime
    
    analyzer = FinancialAnalyzer()
    
    # 获取本月数据
    now = datetime.utcnow()
    month_start = now.replace(day=1)
    
    expense_data = analyzer.get_expense_summary(current_user.id, (month_start, now))
    income_data = analyzer.get_income_summary(current_user.id, (month_start, now))
    category_data = analyzer.get_category_breakdown(current_user.id, (month_start, now))
    
    return jsonify({
        'success': True,
        'data': {
            'expense': expense_data,
            'income': income_data,
            'categories': category_data,
            'period': f'{month_start.strftime("%Y-%m")}月'
        }
    })
