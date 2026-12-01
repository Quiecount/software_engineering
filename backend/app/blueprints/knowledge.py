from flask import Blueprint, g, request

from app import db
from app.models import Knowledge
from app.utils.auth_helper import login_required
from app.utils.response import err, ok

knowledge_bp = Blueprint('knowledge', __name__)

CATEGORIES = ('water', 'electric', 'furniture', 'door', 'network', 'other')


@knowledge_bp.route('', methods=['GET'])
@login_required()
def list_knowledge():
    category = request.args.get('category') or None
    keyword = (request.args.get('keyword') or '').strip()
    query = Knowledge.query
    if category:
        query = query.filter_by(category=category)
    if keyword:
        like = '%%%s%%' % keyword
        query = query.filter(Knowledge.title.like(like))
    items = query.order_by(Knowledge.updated_at.desc()).all()
    return ok([k.to_dict() for k in items])


@knowledge_bp.route('', methods=['POST'])
@login_required(roles=['admin'])
def create_knowledge():
    data = request.get_json(silent=True) or {}
    category = data.get('category') or ''
    title = (data.get('title') or '').strip()
    content = (data.get('content') or '').strip()
    if category not in CATEGORIES:
        return err('请选择适用的报修类型')
    if not title or not content:
        return err('标题和内容不能为空')
    item = Knowledge(category=category, title=title, content=content,
                     created_by=g.current_user.id)
    db.session.add(item)
    db.session.commit()
    return ok(item.to_dict(), '知识条目已发布')


@knowledge_bp.route('/<int:item_id>', methods=['PUT'])
@login_required(roles=['admin'])
def update_knowledge(item_id):
    item = Knowledge.query.get(item_id)
    if item is None:
        return err('知识条目不存在')
    data = request.get_json(silent=True) or {}
    if data.get('category') in CATEGORIES:
        item.category = data.get('category')
    if (data.get('title') or '').strip():
        item.title = data.get('title').strip()
    if (data.get('content') or '').strip():
        item.content = data.get('content').strip()
    db.session.commit()
    return ok(item.to_dict(), '更新成功')


@knowledge_bp.route('/<int:item_id>', methods=['DELETE'])
@login_required(roles=['admin'])
def delete_knowledge(item_id):
    item = Knowledge.query.get(item_id)
    if item is None:
        return err('知识条目不存在')
    db.session.delete(item)
    db.session.commit()
    return ok(None, '删除成功')
