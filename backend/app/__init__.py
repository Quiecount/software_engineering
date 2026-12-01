import os

from flask import Flask, send_from_directory
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy

from app.config import Config

db = SQLAlchemy()


def create_app():
    app = Flask(__name__, static_folder='static', static_url_path='/static')
    app.config.from_object(Config)
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    db.init_app(app)
    CORS(app, supports_credentials=True)

    from app import models  # noqa: F401 确保模型注册
    from app.blueprints.auth import auth_bp
    from app.blueprints.orders import orders_bp
    from app.blueprints.admin import admin_bp
    from app.blueprints.announcements import announcements_bp
    from app.blueprints.knowledge import knowledge_bp
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(orders_bp, url_prefix='/api/orders')
    app.register_blueprint(admin_bp, url_prefix='/api/admin')
    app.register_blueprint(announcements_bp, url_prefix='/api/announcements')
    app.register_blueprint(knowledge_bp, url_prefix='/api/knowledge')

    @app.route('/uploads/<path:filename>')
    def uploaded_file(filename):
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

    @app.errorhandler(404)
    def not_found(e):
        return {'code': 404, 'message': '接口不存在', 'data': None}, 404

    @app.errorhandler(500)
    def server_error(e):
        return {'code': 500, 'message': '服务器内部错误', 'data': None}, 500

    @app.errorhandler(405)
    def method_error(e):
        return {'code': 405, 'message': '请求方法不允许', 'data': None}, 405

    with app.app_context():
        db.create_all()

    return app
