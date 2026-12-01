from datetime import datetime, timedelta
from functools import wraps

import jwt
from flask import g, request

from app.config import Config
from app.utils.response import err


def generate_token(user):
    payload = {
        'user_id': user.id,
        'role': user.role,
        'exp': datetime.utcnow() + timedelta(hours=Config.JWT_EXPIRE_HOURS),
    }
    return jwt.encode(payload, Config.JWT_SECRET, algorithm='HS256')


def login_required(roles=None):
    """JWT 鉴权装饰器，roles 为允许的角色列表，None 表示任意已登录用户"""

    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            auth = request.headers.get('Authorization', '')
            if not auth.startswith('Bearer '):
                return err('未登录或缺少Token', 401)
            try:
                payload = jwt.decode(auth[7:], Config.JWT_SECRET, algorithms=['HS256'])
            except jwt.ExpiredSignatureError:
                return err('Token已过期，请重新登录', 401)
            except jwt.InvalidTokenError:
                return err('无效Token', 401)
            if roles and payload.get('role') not in roles:
                return err('无权限访问', 403)
            from app.models import User
            user = User.query.get(payload.get('user_id'))
            if user is None or user.status != 1:
                return err('账号不存在或已被禁用', 403)
            g.current_user = user
            return f(*args, **kwargs)

        return wrapper

    return decorator
