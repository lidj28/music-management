"""
歌手 API 路由
"""
from flask import Blueprint, request, jsonify
from utils.db import query_db, execute_db

artists_bp = Blueprint('artists', __name__)

@artists_bp.route('', methods=['GET'])
def get_artists():
    """获取所有歌手"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        offset = (page - 1) * per_page

        artists = query_db(
            "SELECT * FROM artists ORDER BY created_at DESC LIMIT ? OFFSET ?",
            (per_page, offset)
        )
        total = query_db("SELECT COUNT(*) as count FROM artists", one=True)

        return jsonify({
            'code': 200,
            'data': artists or [],
            'total': total['count'] if total else 0,
            'page': page,
            'per_page': per_page,
            'message': 'success'
        })
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500

@artists_bp.route('/<int:artist_id>', methods=['GET'])
def get_artist(artist_id):
    """获取歌手详情"""
    try:
        artist = query_db("SELECT * FROM artists WHERE id = ?", (artist_id,), one=True)
        if artist:
            albums = query_db("SELECT * FROM albums WHERE artist_id = ? ORDER BY release_date DESC", (artist_id,))
            artist['albums'] = albums or []
            songs = query_db("SELECT * FROM songs WHERE artist_id = ? ORDER BY play_count DESC", (artist_id,))
            artist['songs'] = songs or []
            return jsonify({'code': 200, 'data': artist, 'message': 'success'})
        return jsonify({'code': 404, 'message': '歌手不存在'}), 404
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500

@artists_bp.route('', methods=['POST'])
def create_artist():
    """创建歌手"""
    try:
        data = request.get_json()
        name = data.get('name')
        if not name:
            return jsonify({'code': 400, 'message': '歌手名称不能为空'}), 400

        result = execute_db(
            "INSERT INTO artists (name, avatar, bio, country) VALUES (?, ?, ?, ?) RETURNING *",
            (name, data.get('avatar', ''), data.get('bio', ''), data.get('country', ''))
        )
        return jsonify({'code': 201, 'data': result, 'message': '创建成功'}), 201
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500

@artists_bp.route('/<int:artist_id>', methods=['PUT'])
def update_artist(artist_id):
    """更新歌手"""
    try:
        data = request.get_json()
        name = data.get('name')
        if not name:
            return jsonify({'code': 400, 'message': '歌手名称不能为空'}), 400

        result = execute_db(
            "UPDATE artists SET name = ?, avatar = ?, bio = ?, country = ? WHERE id = ? RETURNING *",
            (name, data.get('avatar', ''), data.get('bio', ''), data.get('country', ''), artist_id)
        )
        if result:
            return jsonify({'code': 200, 'data': result, 'message': '更新成功'})
        return jsonify({'code': 404, 'message': '歌手不存在'}), 404
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500

@artists_bp.route('/<int:artist_id>', methods=['DELETE'])
def delete_artist(artist_id):
    """删除歌手"""
    try:
        artist = query_db("SELECT id FROM artists WHERE id = ?", (artist_id,), one=True)
        if not artist:
            return jsonify({'code': 404, 'message': '歌手不存在'}), 404
        execute_db("DELETE FROM artists WHERE id = ?", (artist_id,))
        return jsonify({'code': 200, 'message': '删除成功'})
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500
