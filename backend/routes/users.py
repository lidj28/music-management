"""
用户 API 路由
"""
from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
import jwt
import datetime
from utils.db import query_db, execute_db
from config import Config

users_bp = Blueprint('users', __name__)

def generate_token(user_id):
    """生成JWT token"""
    payload = {
        'user_id': user_id,
        'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=Config.JWT_EXPIRATION_HOURS)
    }
    return jwt.encode(payload, Config.SECRET_KEY, algorithm='HS256')

@users_bp.route('/register', methods=['POST'])
def register():
    """用户注册"""
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        email = data.get('email', '')

        if not username or not password:
            return jsonify({'code': 400, 'message': '用户名和密码不能为空'}), 400

        if len(username) < 3:
            return jsonify({'code': 400, 'message': '用户名至少3个字符'}), 400

        if len(password) < 6:
            return jsonify({'code': 400, 'message': '密码至少6个字符'}), 400

        # 检查用户名是否已存在
        existing = query_db("SELECT id FROM users WHERE username = ?", (username,), one=True)
        if existing:
            return jsonify({'code': 400, 'message': '用户名已存在'}), 400

        # 创建用户
        hashed_password = generate_password_hash(password)
        result = execute_db(
            "INSERT INTO users (username, password, email) VALUES (?, ?, ?) RETURNING id, username, email, created_at",
            (username, hashed_password, email)
        )

        return jsonify({'code': 201, 'data': result, 'message': '注册成功'}), 201
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500

@users_bp.route('/login', methods=['POST'])
def login():
    """用户登录"""
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')

        if not username or not password:
            return jsonify({'code': 400, 'message': '用户名和密码不能为空'}), 400

        user = query_db("SELECT * FROM users WHERE username = ?", (username,), one=True)
        if not user:
            return jsonify({'code': 401, 'message': '用户名或密码错误'}), 401

        if not check_password_hash(user['password'], password):
            return jsonify({'code': 401, 'message': '用户名或密码错误'}), 401

        # 生成token
        token = generate_token(user['id'])

        return jsonify({
            'code': 200,
            'data': {
                'token': token,
                'user': {
                    'id': user['id'],
                    'username': user['username'],
                    'email': user['email'],
                    'avatar': user['avatar'],
                    'is_admin': user.get('is_admin', False)
                }
            },
            'message': '登录成功'
        })
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500

@users_bp.route('/profile', methods=['GET'])
def get_profile():
    """获取用户信息"""
    try:
        # 从header获取token
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({'code': 401, 'message': '未登录'}), 401

        token = auth_header.split(' ')[1]
        try:
            payload = jwt.decode(token, Config.SECRET_KEY, algorithms=['HS256'])
            user_id = payload['user_id']
        except jwt.ExpiredSignatureError:
            return jsonify({'code': 401, 'message': 'Token已过期'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'code': 401, 'message': '无效的Token'}), 401

        user = query_db(
            "SELECT id, username, email, avatar, is_admin, created_at FROM users WHERE id = ?",
            (user_id,), one=True
        )
        if user:
            return jsonify({'code': 200, 'data': user, 'message': 'success'})
        return jsonify({'code': 404, 'message': '用户不存在'}), 404
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500

@users_bp.route('/profile', methods=['PUT'])
def update_profile():
    """更新用户信息"""
    try:
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({'code': 401, 'message': '未登录'}), 401

        token = auth_header.split(' ')[1]
        try:
            payload = jwt.decode(token, Config.SECRET_KEY, algorithms=['HS256'])
            user_id = payload['user_id']
        except:
            return jsonify({'code': 401, 'message': '无效的Token'}), 401

        data = request.get_json()
        email = data.get('email', '')
        avatar = data.get('avatar', '')

        result = execute_db(
            "UPDATE users SET email = ?, avatar = ? WHERE id = ? RETURNING id, username, email, avatar",
            (email, avatar, user_id)
        )
        if result:
            return jsonify({'code': 200, 'data': result, 'message': '更新成功'})
        return jsonify({'code': 404, 'message': '用户不存在'}), 404
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500

@users_bp.route('/password', methods=['PUT'])
def change_password():
    """修改密码"""
    try:
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({'code': 401, 'message': '未登录'}), 401

        token = auth_header.split(' ')[1]
        try:
            payload = jwt.decode(token, Config.SECRET_KEY, algorithms=['HS256'])
            user_id = payload['user_id']
        except:
            return jsonify({'code': 401, 'message': '无效的Token'}), 401

        data = request.get_json()
        old_password = data.get('old_password')
        new_password = data.get('new_password')

        if not old_password or not new_password:
            return jsonify({'code': 400, 'message': '请输入旧密码和新密码'}), 400

        if len(new_password) < 6:
            return jsonify({'code': 400, 'message': '新密码至少6个字符'}), 400

        # 验证旧密码
        user = query_db("SELECT * FROM users WHERE id = ?", (user_id,), one=True)
        if not user:
            return jsonify({'code': 404, 'message': '用户不存在'}), 404

        if not check_password_hash(user['password'], old_password):
            return jsonify({'code': 400, 'message': '旧密码错误'}), 400

        # 更新密码
        hashed_password = generate_password_hash(new_password)
        execute_db("UPDATE users SET password = ? WHERE id = ?", (hashed_password, user_id))

        return jsonify({'code': 200, 'message': '密码修改成功'})
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500
