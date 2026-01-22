"""
管理后台 API 路由 - 用于批量添加数据
"""
from flask import Blueprint, request, jsonify
import jwt
from utils.db import execute_db, query_db
from config import Config

admin_bp = Blueprint('admin', __name__)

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

@admin_bp.route('/batch/artists', methods=['POST'])
def batch_add_artists():
    """批量添加歌手"""
    try:
        data = request.get_json()
        artists = data.get('artists', [])

        if not artists:
            return jsonify({'code': 400, 'message': '歌手列表不能为空'}), 400

        added = []
        for artist in artists:
            result = execute_db(
                "INSERT INTO artists (name, avatar, bio, country) VALUES (?, ?, ?, ?)",
                (artist.get('name'), artist.get('avatar', ''), artist.get('bio', ''), artist.get('country', ''))
            )
            if result:
                added.append(artist.get('name'))

        return jsonify({'code': 201, 'message': f'成功添加{len(added)}位歌手', 'data': added}), 201
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500

@admin_bp.route('/batch/albums', methods=['POST'])
def batch_add_albums():
    """批量添加专辑"""
    try:
        data = request.get_json()
        albums = data.get('albums', [])

        if not albums:
            return jsonify({'code': 400, 'message': '专辑列表不能为空'}), 400

        added = []
        for album in albums:
            result = execute_db(
                "INSERT INTO albums (title, artist_id, cover, release_date, description) VALUES (?, ?, ?, ?, ?)",
                (album.get('title'), album.get('artist_id'), album.get('cover', ''),
                 album.get('release_date'), album.get('description', ''))
            )
            if result:
                added.append(album.get('title'))

        return jsonify({'code': 201, 'message': f'成功添加{len(added)}张专辑', 'data': added}), 201
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500

@admin_bp.route('/batch/songs', methods=['POST'])
def batch_add_songs():
    """批量添加歌曲"""
    try:
        data = request.get_json()
        songs = data.get('songs', [])

        if not songs:
            return jsonify({'code': 400, 'message': '歌曲列表不能为空'}), 400

        added = []
        for song in songs:
            result = execute_db(
                "INSERT INTO songs (title, album_id, artist_id, duration, genre, play_count) VALUES (?, ?, ?, ?, ?, ?)",
                (song.get('title'), song.get('album_id'), song.get('artist_id'),
                 song.get('duration', 0), song.get('genre', ''), song.get('play_count', 0))
            )
            if result:
                added.append(song.get('title'))

        return jsonify({'code': 201, 'message': f'成功添加{len(added)}首歌曲', 'data': added}), 201
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500

@admin_bp.route('/stats', methods=['GET'])
def get_stats():
    """获取系统统计信息"""
    try:
        artists_count = query_db("SELECT COUNT(*) as count FROM artists", one=True)
        albums_count = query_db("SELECT COUNT(*) as count FROM albums", one=True)
        songs_count = query_db("SELECT COUNT(*) as count FROM songs", one=True)
        users_count = query_db("SELECT COUNT(*) as count FROM users", one=True)

        return jsonify({
            'code': 200,
            'data': {
                'artists': artists_count['count'] if artists_count else 0,
                'albums': albums_count['count'] if albums_count else 0,
                'songs': songs_count['count'] if songs_count else 0,
                'users': users_count['count'] if users_count else 0
            },
            'message': 'success'
        })
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500

@admin_bp.route('/sample-data', methods=['GET'])
def get_sample_data():
    """获取示例数据格式"""
    return jsonify({
        'code': 200,
        'data': {
            'artists': [
                {
                    'name': '薛之谦',
                    'avatar': 'https://example.com/xzq.jpg',
                    'bio': '中国内地流行乐男歌手',
                    'country': '中国'
                }
            ],
            'albums': [
                {
                    'title': '意外',
                    'artist_id': 1,
                    'cover': 'https://example.com/yiwai.jpg',
                    'release_date': '2013-11-11',
                    'description': '薛之谦第三张专辑'
                }
            ],
            'songs': [
                {
                    'title': '演员',
                    'album_id': 1,
                    'artist_id': 1,
                    'duration': 263,
                    'genre': '流行',
                    'play_count': 5000000
                }
            ]
        },
        'message': '示例数据格式'
    })

# ==================== 用户管理 ====================

@admin_bp.route('/users', methods=['GET'])
def get_all_users():
    """获取所有用户"""
    try:
        users = query_db("SELECT id, username, email, avatar, is_admin, created_at FROM users ORDER BY created_at DESC")
        return jsonify({'code': 200, 'data': users or [], 'message': 'success'})
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500

@admin_bp.route('/users/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    """删除用户 - 管理员不能删除自己"""
    try:
        current_user_id = get_current_user_id()
        if not current_user_id:
            return jsonify({'code': 401, 'message': '请先登录'}), 401

        if not is_admin(current_user_id):
            return jsonify({'code': 403, 'message': '无权限执行此操作'}), 403

        # 不能删除自己
        if user_id == current_user_id:
            return jsonify({'code': 400, 'message': '不能删除自己的账号'}), 400

        user = query_db("SELECT id FROM users WHERE id = ?", (user_id,), one=True)
        if not user:
            return jsonify({'code': 404, 'message': '用户不存在'}), 404

        execute_db("DELETE FROM users WHERE id = ?", (user_id,))

        # 重置自增序列，使下一个ID从当前最大ID+1开始
        max_id = query_db("SELECT MAX(id) as max_id FROM users", one=True)
        new_seq = max_id['max_id'] if max_id and max_id['max_id'] else 0
        execute_db("UPDATE sqlite_sequence SET seq = ? WHERE name = 'users'", (new_seq,))

        return jsonify({'code': 200, 'message': '删除成功'})
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500

@admin_bp.route('/users/<int:user_id>/admin', methods=['PUT'])
def toggle_admin(user_id):
    """切换用户管理员权限"""
    try:
        current_user_id = get_current_user_id()
        if not current_user_id:
            return jsonify({'code': 401, 'message': '请先登录'}), 401

        if not is_admin(current_user_id):
            return jsonify({'code': 403, 'message': '无权限执行此操作'}), 403

        # 不能修改自己的权限
        if user_id == current_user_id:
            return jsonify({'code': 400, 'message': '不能修改自己的权限'}), 400

        user = query_db("SELECT * FROM users WHERE id = ?", (user_id,), one=True)
        if not user:
            return jsonify({'code': 404, 'message': '用户不存在'}), 404

        data = request.get_json()
        new_admin_status = data.get('is_admin', False)

        execute_db("UPDATE users SET is_admin = ? WHERE id = ?", (1 if new_admin_status else 0, user_id))

        return jsonify({
            'code': 200,
            'message': '设为管理员' if new_admin_status else '取消管理员权限',
            'data': {'is_admin': new_admin_status}
        })
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500

# ==================== 数据管理 ====================

@admin_bp.route('/artists/<int:artist_id>', methods=['DELETE'])
def delete_artist(artist_id):
    """删除歌手"""
    try:
        execute_db("DELETE FROM artists WHERE id = ?", (artist_id,))
        return jsonify({'code': 200, 'message': '删除成功'})
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500

@admin_bp.route('/albums/<int:album_id>', methods=['DELETE'])
def delete_album(album_id):
    """删除专辑"""
    try:
        execute_db("DELETE FROM albums WHERE id = ?", (album_id,))
        return jsonify({'code': 200, 'message': '删除成功'})
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500

@admin_bp.route('/songs/<int:song_id>', methods=['DELETE'])
def delete_song(song_id):
    """删除歌曲"""
    try:
        execute_db("DELETE FROM songs WHERE id = ?", (song_id,))
        return jsonify({'code': 200, 'message': '删除成功'})
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500

@admin_bp.route('/comments/<int:comment_id>', methods=['DELETE'])
def delete_comment(comment_id):
    """删除评论"""
    try:
        execute_db("DELETE FROM comments WHERE id = ?", (comment_id,))
        return jsonify({'code': 200, 'message': '删除成功'})
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500
