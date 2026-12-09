import re

import bcrypt
from flask import Blueprint, g, request

from app import db
from app.models import User
from app.utils.auth_helper import generate_token, login_required
from app.utils.response import err, ok

auth_bp = Blueprint('auth', __name__)

PUBLIC_REGISTER_ROLES = ('student', 'worker')
PHONE_RE = re.compile(r'^1[3-9]\d{9}$')


@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json(silent=True) or {}
    username = (data.get('username') or '').strip()
    password = data.get('password') or ''
    role = data.get('role') or ''
    name = (data.get('name') or '').strip()
    phone = (data.get('phone') or '').strip()

    if not username or not password or not role or not name:
        return err('用户名、密码、姓名、角色均为必填项')
    if role not in PUBLIC_REGISTER_ROLES:
        return err('公共注册仅支持学生和维修人员')
    if len(password) < 6:
        return err('密码长度不能少于6位')
    if User.query.filter_by(username=username).first():
        return err('用户名已存在')
    if not phone:
        return err('联系电话为必填项')
    if not PHONE_RE.match(phone):
        return err('请输入正确的11位手机号')

    hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    user = User(
        username=username,
        password=hashed,
        role=role,
        name=name,
        phone=phone or None,
        building=(data.get('building') or '').strip() or None,
        room=(data.get('room') or '').strip() or None,
        specialty=(data.get('specialty') or '').strip() or None,
        area=(data.get('area') or '').strip() or None,
    )
    db.session.add(user)
    db.session.commit()
    return ok({'token': generate_token(user), 'user': user.to_dict()}, '注册成功')


@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json(silent=True) or {}
    username = (data.get('username') or '').strip()
    password = data.get('password') or ''
    if not username or not password:
        return err('请输入用户名和密码')

    user = User.query.filter_by(username=username).first()
    if user is None:
        return err('用户不存在')
    try:
        if not bcrypt.checkpw(password.encode('utf-8'), user.password.encode('utf-8')):
            return err('密码错误')
    except ValueError:
        return err('密码校验失败，请联系管理员')
    if user.status != 1:
        return err('账号已被禁用，请联系管理员')

    return ok({'token': generate_token(user), 'user': user.to_dict()}, '登录成功')


@auth_bp.route('/profile', methods=['GET'])
@login_required()
def get_profile():
    return ok(g.current_user.to_dict())


@auth_bp.route('/profile', methods=['PUT'])
@login_required()
def update_profile():
    data = request.get_json(silent=True) or {}
    user = g.current_user
    if (data.get('name') or '').strip():
        user.name = data.get('name').strip()
    user.phone = (data.get('phone') or '').strip() or None
    if user.role == 'student':
        user.building = (data.get('building') or '').strip() or None
        user.room = (data.get('room') or '').strip() or None
    # 工种(specialty)与负责区域(area)属于管理调度配置，维修人员不可自行修改，
    # 仅管理员可通过 PUT /api/admin/users/<id> 调整，保证派单规则可控
    db.session.commit()
    return ok(user.to_dict(), '更新成功')
