"""
评论 API 路由
"""
from flask import Blueprint, request, jsonify
import jwt
from utils.db import query_db, execute_db
from config import Config

comments_bp = Blueprint('comments', __name__)

def get_current_user_id():
    """从token获取当前用户ID"""
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return None
    try:
        token = auth_header.split(' ')[1]
        payload = jwt.decode(token, Config.SECRET_KEY, algorithms=['HS256'])
        return payload['user_id']
    except:
        return None

def is_admin(user_id):
    """检查用户是否是管理员"""
    if not user_id:
        return False
    user = query_db("SELECT is_admin FROM users WHERE id = ?", (user_id,), one=True)
    return user and user.get('is_admin', False)

@comments_bp.route('/songs/<int:song_id>/comments', methods=['GET'])
def get_song_comments(song_id):
    """获取歌曲评论"""
    try:
        sql = """
            SELECT c.*, u.username, u.avatar as user_avatar
            FROM comments c
            LEFT JOIN users u ON c.user_id = u.id
            WHERE c.song_id = ?
            ORDER BY c.created_at DESC
        """
        comments = query_db(sql, (song_id,))

        # 计算平均评分
        avg_sql = "SELECT AVG(rating) as avg_rating, COUNT(*) as count FROM comments WHERE song_id = ?"
        stats = query_db(avg_sql, (song_id,), one=True)

        return jsonify({
            'code': 200,
            'data': {
                'comments': comments or [],
                'avg_rating': round(float(stats['avg_rating']), 1) if stats and stats['avg_rating'] else 0,
                'total': stats['count'] if stats else 0
            },
            'message': 'success'
        })
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500

@comments_bp.route('/songs/<int:song_id>/comments', methods=['POST'])
def create_comment(song_id):
    """添加评论"""
    try:
        user_id = get_current_user_id()
        if not user_id:
            return jsonify({'code': 401, 'message': '请先登录'}), 401

        # 检查歌曲是否存在
        song = query_db("SELECT id FROM songs WHERE id = ?", (song_id,), one=True)
        if not song:
            return jsonify({'code': 404, 'message': '歌曲不存在'}), 404

        data = request.get_json()
        content = data.get('content', '')
        rating = data.get('rating')

        if not rating or rating < 1 or rating > 5:
            return jsonify({'code': 400, 'message': '评分必须在1-5之间'}), 400

        result = execute_db(
            "INSERT INTO comments (user_id, song_id, content, rating) VALUES (?, ?, ?, ?) RETURNING *",
            (user_id, song_id, content, rating)
        )
        return jsonify({'code': 201, 'data': result, 'message': '评论成功'}), 201
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500

@comments_bp.route('/comments/<int:comment_id>', methods=['DELETE'])
def delete_comment(comment_id):
    """删除评论 - 评论者本人或管理员可删除"""
    try:
        user_id = get_current_user_id()
        if not user_id:
            return jsonify({'code': 401, 'message': '请先登录'}), 401

        comment = query_db("SELECT * FROM comments WHERE id = ?", (comment_id,), one=True)
        if not comment:
            return jsonify({'code': 404, 'message': '评论不存在'}), 404

        # 评论者本人或管理员可删除
        if comment['user_id'] != user_id and not is_admin(user_id):
            return jsonify({'code': 403, 'message': '无权删除此评论'}), 403

        execute_db("DELETE FROM comments WHERE id = ?", (comment_id,))
        return jsonify({'code': 200, 'message': '删除成功'})
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500
