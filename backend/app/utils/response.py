def ok(data=None, message='success'):
    return {'code': 0, 'message': message, 'data': data}


def err(message='error', code=1):
    return {'code': code, 'message': message, 'data': None}


def page(data_list, total, page_no, page_size):
    return {
        'list': data_list,
        'total': total,
        'page': page_no,
        'page_size': page_size,
    }
