"""
播放列表 API 路由
"""
from flask import Blueprint, request, jsonify
import jwt
from utils.db import query_db, execute_db
from config import Config

playlists_bp = Blueprint('playlists', __name__)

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

@playlists_bp.route('', methods=['GET'])
def get_playlists():
    """获取播放列表"""
    try:
        user_id = get_current_user_id()

        # 公开的播放列表或自己的播放列表
        if user_id:
            sql = """
                SELECT p.*, u.username,
                       (SELECT COUNT(*) FROM playlist_songs WHERE playlist_id = p.id) as song_count
                FROM playlists p
                LEFT JOIN users u ON p.user_id = u.id
                WHERE p.is_public = 1 OR p.user_id = ?
                ORDER BY p.created_at DESC
            """
            playlists = query_db(sql, (user_id,))
        else:
            sql = """
                SELECT p.*, u.username,
                       (SELECT COUNT(*) FROM playlist_songs WHERE playlist_id = p.id) as song_count
                FROM playlists p
                LEFT JOIN users u ON p.user_id = u.id
                WHERE p.is_public = 1
                ORDER BY p.created_at DESC
            """
            playlists = query_db(sql)

        total = len(playlists) if playlists else 0
        return jsonify({'code': 200, 'data': playlists or [], 'total': total, 'message': 'success'})
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500

@playlists_bp.route('/my', methods=['GET'])
def get_my_playlists():
    """获取我的播放列表"""
    try:
        user_id = get_current_user_id()
        if not user_id:
            return jsonify({'code': 401, 'message': '请先登录'}), 401

        sql = """
            SELECT p.*,
                   (SELECT COUNT(*) FROM playlist_songs WHERE playlist_id = p.id) as song_count
            FROM playlists p
            WHERE p.user_id = ?
            ORDER BY p.created_at DESC
        """
        playlists = query_db(sql, (user_id,))
        return jsonify({'code': 200, 'data': playlists or [], 'message': 'success'})
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500

@playlists_bp.route('/<int:playlist_id>', methods=['GET'])
def get_playlist(playlist_id):
    """获取播放列表详情"""
    try:
        sql = """
            SELECT p.*, u.username
            FROM playlists p
            LEFT JOIN users u ON p.user_id = u.id
            WHERE p.id = ?
        """
        playlist = query_db(sql, (playlist_id,), one=True)

        if not playlist:
            return jsonify({'code': 404, 'message': '播放列表不存在'}), 404

        # 获取播放列表中的歌曲
        songs_sql = """
            SELECT s.*, ar.name as artist_name, a.title as album_title, ps.added_at
            FROM playlist_songs ps
            JOIN songs s ON ps.song_id = s.id
            LEFT JOIN artists ar ON s.artist_id = ar.id
            LEFT JOIN albums a ON s.album_id = a.id
            WHERE ps.playlist_id = ?
            ORDER BY ps.added_at DESC
        """
        songs = query_db(songs_sql, (playlist_id,))
        playlist['songs'] = songs or []

        return jsonify({'code': 200, 'data': playlist, 'message': 'success'})
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500

@playlists_bp.route('', methods=['POST'])
def create_playlist():
    """创建播放列表"""
    try:
        user_id = get_current_user_id()
        if not user_id:
            return jsonify({'code': 401, 'message': '请先登录'}), 401

        data = request.get_json()
        name = data.get('name')
        if not name:
            return jsonify({'code': 400, 'message': '播放列表名称不能为空'}), 400

        result = execute_db(
            "INSERT INTO playlists (name, user_id, description, is_public) VALUES (?, ?, ?, ?) RETURNING *",
            (name, user_id, data.get('description', ''), data.get('is_public', True))
        )
        return jsonify({'code': 201, 'data': result, 'message': '创建成功'}), 201
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500

@playlists_bp.route('/<int:playlist_id>', methods=['DELETE'])
def delete_playlist(playlist_id):
    """删除播放列表"""
    try:
        user_id = get_current_user_id()
        if not user_id:
            return jsonify({'code': 401, 'message': '请先登录'}), 401

        playlist = query_db("SELECT * FROM playlists WHERE id = ?", (playlist_id,), one=True)
        if not playlist:
            return jsonify({'code': 404, 'message': '播放列表不存在'}), 404
        if playlist['user_id'] != user_id:
            return jsonify({'code': 403, 'message': '无权删除此播放列表'}), 403

        execute_db("DELETE FROM playlists WHERE id = ?", (playlist_id,))
        return jsonify({'code': 200, 'message': '删除成功'})
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500

@playlists_bp.route('/<int:playlist_id>', methods=['PUT'])
def update_playlist(playlist_id):
    """更新播放列表"""
    try:
        user_id = get_current_user_id()
        if not user_id:
            return jsonify({'code': 401, 'message': '请先登录'}), 401

        playlist = query_db("SELECT * FROM playlists WHERE id = ?", (playlist_id,), one=True)
        if not playlist:
            return jsonify({'code': 404, 'message': '播放列表不存在'}), 404
        if playlist['user_id'] != user_id:
            return jsonify({'code': 403, 'message': '无权修改此播放列表'}), 403

        data = request.get_json()
        name = data.get('name')
        if not name:
            return jsonify({'code': 400, 'message': '播放列表名称不能为空'}), 400

        result = execute_db(
            "UPDATE playlists SET name = ?, description = ?, is_public = ? WHERE id = ? RETURNING *",
            (name, data.get('description', ''), data.get('is_public', True), playlist_id)
        )
        return jsonify({'code': 200, 'data': result, 'message': '更新成功'})
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500

@playlists_bp.route('/<int:playlist_id>/songs', methods=['POST'])
def add_song_to_playlist(playlist_id):
    """添加歌曲到播放列表"""
    try:
        user_id = get_current_user_id()
        if not user_id:
            return jsonify({'code': 401, 'message': '请先登录'}), 401

        playlist = query_db("SELECT * FROM playlists WHERE id = ?", (playlist_id,), one=True)
        if not playlist:
            return jsonify({'code': 404, 'message': '播放列表不存在'}), 404
        if playlist['user_id'] != user_id:
            return jsonify({'code': 403, 'message': '无权操作此播放列表'}), 403

        data = request.get_json()
        song_id = data.get('song_id')
        if not song_id:
            return jsonify({'code': 400, 'message': '歌曲ID不能为空'}), 400

        # 检查歌曲是否存在
        song = query_db("SELECT id FROM songs WHERE id = ?", (song_id,), one=True)
        if not song:
            return jsonify({'code': 404, 'message': '歌曲不存在'}), 404

        # 检查是否已添加
        existing = query_db(
            "SELECT id FROM playlist_songs WHERE playlist_id = ? AND song_id = ?",
            (playlist_id, song_id), one=True
        )
        if existing:
            return jsonify({'code': 400, 'message': '歌曲已在播放列表中'}), 400

        execute_db(
            "INSERT INTO playlist_songs (playlist_id, song_id) VALUES (?, ?)",
            (playlist_id, song_id)
        )
        return jsonify({'code': 201, 'message': '添加成功'}), 201
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500

@playlists_bp.route('/<int:playlist_id>/songs/<int:song_id>', methods=['DELETE'])
def remove_song_from_playlist(playlist_id, song_id):
    """从播放列表移除歌曲"""
    try:
        user_id = get_current_user_id()
        if not user_id:
            return jsonify({'code': 401, 'message': '请先登录'}), 401

        playlist = query_db("SELECT * FROM playlists WHERE id = ?", (playlist_id,), one=True)
        if not playlist:
            return jsonify({'code': 404, 'message': '播放列表不存在'}), 404
        if playlist['user_id'] != user_id:
            return jsonify({'code': 403, 'message': '无权操作此播放列表'}), 403

        execute_db(
            "DELETE FROM playlist_songs WHERE playlist_id = ? AND song_id = ?",
            (playlist_id, song_id)
        )
        return jsonify({'code': 200, 'message': '移除成功'})
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500
