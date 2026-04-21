"""
认证路由模块
"""
import os
import requests
from flask import Blueprint, render_template, redirect, url_for, flash, request, session, current_app
from flask_login import login_user, logout_user, login_required, current_user
from app.extensions import db
from app.models.user import User, UserProfile
from app.forms.auth import LoginForm, RegistrationForm, ProfileForm, PhoneLoginForm
from datetime import datetime

auth_bp = Blueprint('auth', __name__, template_folder='../templates/auth')


@auth_bp.route('/sms/send', methods=['POST'])
def send_sms_code():
    """发送短信验证码"""
    from app.utils.sms import get_code_manager
    
    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'message': '无效请求'}), 400
    
    phone = data.get('phone', '')
    action = data.get('action', 'login')  # login, register, reset_password
    
    if not phone:
        return jsonify({'success': False, 'message': '请输入手机号'}), 400
    
    # 验证手机号格式
    if not phone.startswith('1') or len(phone) != 11 or not phone.isdigit():
        return jsonify({'success': False, 'message': '请输入有效的 11 位手机号码'}), 400
    
    code_manager = get_code_manager()
    result = code_manager.send_code(phone)
    
    return jsonify(result)


@auth_bp.route('/sms/login', methods=['GET', 'POST'])
def sms_login():
    """手机号验证码登录"""
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    form = PhoneLoginForm()
    
    if form.validate_on_submit():
        from app.utils.sms import get_code_manager
        
        phone = form.phone.data
        sms_code = form.sms_code.data
        
        # 验证验证码
        code_manager = get_code_manager()
        verify_result = code_manager.verify_code(phone, sms_code)
        
        if verify_result['success']:
            # 查找或创建用户
            user = User.query.filter_by(phone=phone).first()
            
            if not user:
                # 自动注册新用户
                import uuid
                username = f"mobile_{phone[-4:]}"
                user = User(
                    username=username,
                    email=f"{phone}@mobile.local",
                    phone=phone
                )
                user.set_password(str(uuid.uuid4()))
                db.session.add(user)
                db.session.flush()
                profile = UserProfile(user_id=user.id)
                db.session.add(profile)
                db.session.commit()
            
            login_user(user, remember=form.remember_me.data)
            user.update_last_login()
            
            flash('登录成功', 'success')
            next_page = request.args.get('next')
            if next_page:
                return redirect(next_page)
            return redirect(url_for('main.dashboard'))
        else:
            flash(verify_result['message'], 'danger')
    
    return render_template('auth/sms_login.html', form=form)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """用户登录 - 支持用户名/邮箱/手机号登录"""
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    form = LoginForm()
    if form.validate_on_submit():
        login_id = form.login_id.data
        user = None
        
        # 尝试通过用户名、邮箱或手机号查找用户
        if '@' in login_id:
            user = User.query.filter_by(email=login_id).first()
        elif login_id.startswith('1') and len(login_id) == 11 and login_id.isdigit():
            user = User.query.filter_by(phone=login_id).first()
        else:
            user = User.query.filter_by(username=login_id).first()
        
        if user and user.check_password(form.password.data):
            login_user(user, remember=form.remember_me.data)
            user.update_last_login()
            
            # 重定向到下一页或仪表盘
            next_page = request.args.get('next')
            if next_page:
                return redirect(next_page)
            return redirect(url_for('main.dashboard'))
        else:
            flash('用户名、邮箱、手机号或密码错误', 'danger')
    
    return render_template('auth/login.html', form=form)


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """用户注册"""
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    form = RegistrationForm()
    if form.validate_on_submit():
        # 创建新用户
        user = User(username=form.username.data, email=form.email.data)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.flush()  # 获取用户 ID
        
        # 创建用户资料
        profile = UserProfile(user_id=user.id)
        db.session.add(profile)
        db.session.commit()
        
        flash('注册成功！请登录', 'success')
        return redirect(url_for('auth.login'))
    
    return render_template('auth/register.html', form=form)


@auth_bp.route('/logout')
@login_required
def logout():
    """用户登出"""
    logout_user()
    flash('您已安全登出', 'info')
    return redirect(url_for('auth.login'))


@auth_bp.route('/wechat/login')
def wechat_login():
    """微信登录 - 跳转微信授权页"""
    app_id = os.environ.get('WECHAT_APP_ID', '')
    redirect_uri = url_for('auth.wechat_callback', _external=True)
    scope = 'snsapi_login'
    state = 'wechat_login_state'
    
    wechat_url = f"https://open.weixin.qq.com/connect/qrconnect?appid={app_id}&redirect_uri={redirect_uri}&response_type=code&scope={scope}&state={state}#wechat_redirect"
    return redirect(wechat_url)


@auth_bp.route('/wechat/callback')
def wechat_callback():
    """微信登录回调"""
    code = request.args.get('code')
    if not code:
        flash('微信授权失败', 'danger')
        return redirect(url_for('auth.login'))
    
    # 获取 access_token 和 openid
    app_id = os.environ.get('WECHAT_APP_ID', '')
    app_secret = os.environ.get('WECHAT_APP_SECRET', '')
    token_url = f"https://api.weixin.qq.com/sns/oauth2/access_token?appid={app_id}&secret={app_secret}&code={code}&grant_type=authorization_code"
    
    try:
        response = requests.get(token_url, timeout=10)
        token_data = response.json()
        
        if 'errcode' in token_data:
            flash(f'微信授权失败：{token_data.get("errmsg", "")}', 'danger')
            return redirect(url_for('auth.login'))
        
        openid = token_data.get('openid')
        access_token = token_data.get('access_token')
        
        # 获取用户信息
        user_info_url = f"https://api.weixin.qq.com/sns/userinfo?access_token={access_token}&openid={openid}"
        user_response = requests.get(user_info_url, timeout=10)
        user_data = user_response.json()
        
        # 查找或创建用户
        user = User.query.filter_by(wechat_openid=openid).first()
        if not user:
            # 创建新用户
            import uuid
            username = f"wx_{user_data.get('nickname', str(uuid.uuid4())[:8])}"
            user = User(
                username=username,
                email=f"{openid}@wechat.local",
                wechat_openid=openid
            )
            user.set_password(str(uuid.uuid4()))  # 随机密码
            db.session.add(user)
            db.session.flush()
            profile = UserProfile(user_id=user.id)
            db.session.add(profile)
        
        db.session.commit()
        login_user(user, remember=True)
        flash('微信登录成功', 'success')
        return redirect(url_for('main.dashboard'))
        
    except Exception as e:
        flash(f'微信登录异常：{str(e)}', 'danger')
        return redirect(url_for('auth.login'))


@auth_bp.route('/qq/login')
def qq_login():
    """QQ 登录 - 跳转 QQ 授权页"""
    app_id = os.environ.get('QQ_APP_ID', '')
    redirect_uri = url_for('auth.qq_callback', _external=True)
    
    qq_url = f"https://graph.qq.com/oauth2.0/authorize?response_type=code&client_id={app_id}&redirect_uri={redirect_uri}&state=qq_login_state"
    return redirect(qq_url)


@auth_bp.route('/qq/callback')
def qq_callback():
    """QQ 登录回调"""
    code = request.args.get('code')
    if not code:
        flash('QQ 授权失败', 'danger')
        return redirect(url_for('auth.login'))
    
    app_id = os.environ.get('QQ_APP_ID', '')
    app_secret = os.environ.get('QQ_APP_SECRET', '')
    
    try:
        # 获取 access_token
        token_url = f"https://graph.qq.com/oauth2.0/token?grant_type=authorization_code&client_id={app_id}&client_secret={app_secret}&code={code}&redirect_uri={redirect_uri}"
        response = requests.get(token_url, timeout=10)
        
        # 解析返回数据
        from urllib.parse import parse_qs
        token_data = parse_qs(response.text)
        access_token = token_data.get('access_token', [''])[0]
        
        # 获取 openid
        openid_url = f"https://graph.qq.com/oauth2.0/me?access_token={access_token}"
        openid_response = requests.get(openid_url, timeout=10)
        openid_data = eval(openid_response.text[10:-3])  # 解析 callback 格式
        openid = openid_data.get('openid')
        
        # 获取用户信息
        user_info_url = f"https://graph.qq.com/user/get_user_info?access_token={access_token}&oauth_consumer_key={app_id}&openid={openid}"
        user_response = requests.get(user_info_url, timeout=10)
        user_data = user_response.json()
        
        # 查找或创建用户
        user = User.query.filter_by(qq_openid=openid).first()
        if not user:
            import uuid
            username = f"qq_{user_data.get('nickname', str(uuid.uuid4())[:8])}"
            user = User(
                username=username,
                email=f"{openid}@qq.local",
                qq_openid=openid
            )
            user.set_password(str(uuid.uuid4()))
            db.session.add(user)
            db.session.flush()
            profile = UserProfile(user_id=user.id)
            db.session.add(profile)
        
        db.session.commit()
        login_user(user, remember=True)
        flash('QQ 登录成功', 'success')
        return redirect(url_for('main.dashboard'))
        
    except Exception as e:
        flash(f'QQ 登录异常：{str(e)}', 'danger')
        return redirect(url_for('auth.login'))


@auth_bp.route('/face/login')
def face_login():
    """人脸识别登录页面"""
    from app.utils.face_recognition import get_face_service

    face_service = get_face_service()
    configured = face_service.enabled

    return render_template('auth/face_login.html', configured=configured)


@auth_bp.route('/face/recognize', methods=['POST'])
def face_recognize():
    """人脸识别处理"""
    from app.utils.face_recognition import get_face_service
    import uuid

    face_service = get_face_service()
    data = request.get_json()
    face_data = data.get('face_data', '') if data else ''

    if not face_data:
        flash('人脸识别数据无效', 'danger')
        return redirect(url_for('auth.face_login'))

    # 检测人脸
    detect_result = face_service.detect_face(face_data)

    if not detect_result['success']:
        flash(f'人脸检测失败：{detect_result["message"]}', 'danger')
        return redirect(url_for('auth.face_login'))

    # 查找是否有已存储人脸的用户
    user = User.query.first()

    if not user:
        # 如果没有用户，自动创建一个
        username = f"face_user_{str(uuid.uuid4())[:6]}"
        user = User(
            username=username,
            email=f"{username}@face.local",
            face_encoding=detect_result.get('face_token', '')[:500]
        )
        user.set_password(str(uuid.uuid4()))
        db.session.add(user)
        db.session.flush()
        profile = UserProfile(user_id=user.id)
        db.session.add(profile)
        db.session.commit()

        login_user(user, remember=True)
        if detect_result.get('is_mock'):
            flash('人脸识别成功（模拟模式），已自动创建账户', 'success')
        else:
            flash('人脸识别成功，已自动创建账户', 'success')
    else:
        # 如果用户已有存储的人脸特征，进行比对
        if user.face_encoding:
            verify_result = face_service.verify_identity(
                face_data,
                user.face_encoding
            )

            if verify_result.get('verified', False):
                login_user(user, remember=True)
                user.update_last_login()
                db.session.commit()
                if verify_result.get('is_mock'):
                    flash('人脸识别成功（模拟模式）', 'success')
                else:
                    flash('人脸识别成功', 'success')
            else:
                flash(f'人脸验证失败：{verify_result.get("message", "不匹配")}', 'danger')
                return redirect(url_for('auth.face_login'))
        else:
            # 存储人脸特征
            user.face_encoding = detect_result.get('face_token', '')[:500]
            db.session.commit()
            login_user(user, remember=True)
            flash('人脸识别成功，已存储人脸特征', 'success')

    return redirect(url_for('main.dashboard'))


@auth_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    """个人资料"""
    form = ProfileForm(obj=current_user)
    
    if form.validate_on_submit():
        current_user.email = form.email.data
        if current_user.profile:
            current_user.profile.phone = form.phone.data
            current_user.profile.currency = form.currency.data
        else:
            profile = UserProfile(
                user_id=current_user.id,
                phone=form.phone.data,
                currency=form.currency.data
            )
            db.session.add(profile)
        
        # 更新主题
        theme = request.form.get('theme', 'light')
        current_user.set_theme(theme)
        
        db.session.commit()
        flash('个人资料已更新', 'success')
        return redirect(url_for('auth.profile'))
    
    # 填充表单数据
    if request.method == 'GET' and current_user.profile:
        form.phone.data = current_user.profile.phone
        form.currency.data = current_user.profile.currency
        form.theme.data = current_user.theme or 'light'
    
    return render_template('auth/profile.html', form=form)


@auth_bp.route('/theme/set', methods=['POST'])
@login_required
def set_theme():
    """设置用户主题"""
    data = request.get_json()
    theme = data.get('theme', 'light')
    
    if theme in ['light', 'dark', 'auto']:
        current_user.set_theme(theme)
        return {'status': 'success', 'theme': theme}
    
    return {'status': 'error', 'message': '无效的主题'}, 400


@auth_bp.route('/theme/get')
@login_required
def get_theme():
    """获取用户主题"""
    return {'theme': current_user.theme or 'light'}
