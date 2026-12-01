from datetime import datetime

from flask import Blueprint, g, request

from app import db
from app.models import Announcement
from app.utils.auth_helper import login_required
from app.utils.response import err, ok

announcements_bp = Blueprint('announcements', __name__)


def _parse_time(value):
    value = (value or '').strip()
    if not value:
        return None
    for fmt in ('%Y-%m-%d %H:%M', '%Y-%m-%d %H:%M:%S', '%Y-%m-%d', '%Y-%m-%dT%H:%M'):
        try:
            return datetime.strptime(value, fmt)
        except ValueError:
            continue
    return None


@announcements_bp.route('', methods=['GET'])
@login_required()
def list_announcements():
    query = Announcement.query
    if g.current_user.role != 'admin':
        query = query.filter(db.or_(Announcement.expire_at.is_(None),
                                    Announcement.expire_at >= datetime.now()))
    try:
        limit = int(request.args.get('limit', 0) or 0)
    except ValueError:
        limit = 0
    if limit > 0:
        items = query.order_by(Announcement.created_at.desc()).limit(limit).all()
    else:
        items = query.order_by(Announcement.created_at.desc()).all()
    return ok([a.to_dict() for a in items])


@announcements_bp.route('', methods=['POST'])
@login_required(roles=['admin'])
def create_announcement():
    data = request.get_json(silent=True) or {}
    title = (data.get('title') or '').strip()
    content = (data.get('content') or '').strip()
    if not title or not content:
        return err('标题和内容不能为空')

    expire_at = _parse_time(data.get('expire_at'))
    if data.get('expire_at') and expire_at is None:
        return err('有效期格式不正确')
    item = Announcement(title=title, content=content, expire_at=expire_at,
                        created_by=g.current_user.id)
    db.session.add(item)
    db.session.commit()
    return ok(item.to_dict(), '发布成功')


@announcements_bp.route('/<int:anno_id>', methods=['PUT'])
@login_required(roles=['admin'])
def update_announcement(anno_id):
    item = Announcement.query.get(anno_id)
    if item is None:
        return err('公告不存在')
    data = request.get_json(silent=True) or {}
    if (data.get('title') or '').strip():
        item.title = data.get('title').strip()
    if (data.get('content') or '').strip():
        item.content = data.get('content').strip()
    if 'expire_at' in data:
        expire_at = _parse_time(data.get('expire_at'))
        if data.get('expire_at') and expire_at is None:
            return err('有效期格式不正确')
        item.expire_at = expire_at
    db.session.commit()
    return ok(item.to_dict(), '更新成功')


@announcements_bp.route('/<int:anno_id>', methods=['DELETE'])
@login_required(roles=['admin'])
def delete_announcement(anno_id):
    item = Announcement.query.get(anno_id)
    if item is None:
        return err('公告不存在')
    db.session.delete(item)
    db.session.commit()
    return ok(None, '删除成功')
