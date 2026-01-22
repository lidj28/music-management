"""
专辑 API 路由
"""
from flask import Blueprint, request, jsonify
from utils.db import query_db, execute_db

albums_bp = Blueprint('albums', __name__)

@albums_bp.route('', methods=['GET'])
def get_albums():
    """获取所有专辑"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        offset = (page - 1) * per_page

        sql = """
            SELECT a.*, ar.name as artist_name
            FROM albums a
            LEFT JOIN artists ar ON a.artist_id = ar.id
            ORDER BY a.release_date DESC
            LIMIT ? OFFSET ?
        """
        albums = query_db(sql, (per_page, offset))
        total = query_db("SELECT COUNT(*) as count FROM albums", one=True)

        return jsonify({
            'code': 200,
            'data': albums or [],
            'total': total['count'] if total else 0,
            'page': page,
            'per_page': per_page,
            'message': 'success'
        })
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500

@albums_bp.route('/<int:album_id>', methods=['GET'])
def get_album(album_id):
    """获取专辑详情"""
    try:
        sql = """
            SELECT a.*, ar.name as artist_name
            FROM albums a
            LEFT JOIN artists ar ON a.artist_id = ar.id
            WHERE a.id = ?
        """
        album = query_db(sql, (album_id,), one=True)
        if album:
            songs = query_db("SELECT * FROM songs WHERE album_id = ? ORDER BY id", (album_id,))
            album['songs'] = songs or []
            return jsonify({'code': 200, 'data': album, 'message': 'success'})
        return jsonify({'code': 404, 'message': '专辑不存在'}), 404
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500

@albums_bp.route('', methods=['POST'])
def create_album():
    """创建专辑"""
    try:
        data = request.get_json()
        title = data.get('title')
        artist_id = data.get('artist_id')

        if not title or not artist_id:
            return jsonify({'code': 400, 'message': '专辑名称和歌手ID不能为空'}), 400

        result = execute_db(
            "INSERT INTO albums (title, artist_id, cover, release_date, description) VALUES (?, ?, ?, ?, ?) RETURNING *",
            (title, artist_id, data.get('cover', ''), data.get('release_date'), data.get('description', ''))
        )
        return jsonify({'code': 201, 'data': result, 'message': '创建成功'}), 201
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500

@albums_bp.route('/<int:album_id>', methods=['PUT'])
def update_album(album_id):
    """更新专辑"""
    try:
        data = request.get_json()
        title = data.get('title')
        artist_id = data.get('artist_id')

        if not title or not artist_id:
            return jsonify({'code': 400, 'message': '专辑名称和歌手ID不能为空'}), 400

        result = execute_db(
            "UPDATE albums SET title = ?, artist_id = ?, cover = ?, release_date = ?, description = ? WHERE id = ? RETURNING *",
            (title, artist_id, data.get('cover', ''), data.get('release_date'), data.get('description', ''), album_id)
        )
        if result:
            return jsonify({'code': 200, 'data': result, 'message': '更新成功'})
        return jsonify({'code': 404, 'message': '专辑不存在'}), 404
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500

@albums_bp.route('/<int:album_id>', methods=['DELETE'])
def delete_album(album_id):
    """删除专辑"""
    try:
        album = query_db("SELECT id FROM albums WHERE id = ?", (album_id,), one=True)
        if not album:
            return jsonify({'code': 404, 'message': '专辑不存在'}), 404
        execute_db("DELETE FROM albums WHERE id = ?", (album_id,))
        return jsonify({'code': 200, 'message': '删除成功'})
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500
