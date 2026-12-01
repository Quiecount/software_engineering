import os
import time
import uuid

from flask import current_app, request
from werkzeug.utils import secure_filename

from app.utils.response import err


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']


def save_image(file_item):
    """保存单张图片，返回存储文件名；失败返回 None"""
    if file_item is None or file_item.filename == '':
        return None
    if not allowed_file(secure_filename(file_item.filename or '')):
        return None
    ext = file_item.filename.rsplit('.', 1)[1].lower()
    folder = current_app.config['UPLOAD_FOLDER']
    os.makedirs(folder, exist_ok=True)
    filename = '%s_%s.%s' % (time.strftime('%Y%m%d%H%M%S'), uuid.uuid4().hex[:8], ext)
    file_item.save(os.path.join(folder, filename))
    return filename
