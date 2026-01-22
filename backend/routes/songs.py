"""
歌曲 API 路由
"""
from flask import Blueprint, request, jsonify
from utils.db import query_db, execute_db

songs_bp = Blueprint('songs', __name__)

@songs_bp.route('', methods=['GET'])
def get_songs():
    """获取所有歌曲"""
    try:
        # 支持分页
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        offset = (page - 1) * per_page

        sql = """
            SELECT s.*, a.title as album_title, ar.name as artist_name
            FROM songs s
            LEFT JOIN albums a ON s.album_id = a.id
            LEFT JOIN artists ar ON s.artist_id = ar.id
            ORDER BY s.play_count DESC
            LIMIT ? OFFSET ?
        """
        songs = query_db(sql, (per_page, offset))

        # 获取总数
        total = query_db("SELECT COUNT(*) as count FROM songs", one=True)

        return jsonify({
            'code': 200,
            'data': songs,
            'total': total['count'] if total else 0,
            'page': page,
            'per_page': per_page,
            'message': 'success'
        })
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500

@songs_bp.route('/<int:song_id>', methods=['GET'])
def get_song(song_id):
    """获取歌曲详情"""
    try:
        sql = """
            SELECT s.*, a.title as album_title, a.cover as album_cover, ar.name as artist_name
            FROM songs s
            LEFT JOIN albums a ON s.album_id = a.id
            LEFT JOIN artists ar ON s.artist_id = ar.id
            WHERE s.id = ?
        """
        song = query_db(sql, (song_id,), one=True)
        if song:
            # 获取评论
            comments = query_db("""
                SELECT c.*, u.username
                FROM comments c
                LEFT JOIN users u ON c.user_id = u.id
                WHERE c.song_id = ?
                ORDER BY c.created_at DESC
            """, (song_id,))
            song['comments'] = comments

            # 计算平均评分
            avg_rating = query_db("SELECT AVG(rating) as avg_rating FROM comments WHERE song_id = ?", (song_id,), one=True)
            song['avg_rating'] = round(float(avg_rating['avg_rating']), 1) if avg_rating and avg_rating['avg_rating'] else 0

            return jsonify({'code': 200, 'data': song, 'message': 'success'})
        return jsonify({'code': 404, 'message': '歌曲不存在'}), 404
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500

@songs_bp.route('', methods=['POST'])
def create_song():
    """创建歌曲"""
    try:
        data = request.get_json()
        title = data.get('title')
        artist_id = data.get('artist_id')

        if not title or not artist_id:
            return jsonify({'code': 400, 'message': '歌曲名称和歌手ID不能为空'}), 400

        album_id = data.get('album_id')
        duration = data.get('duration', 0)
        genre = data.get('genre', '')

        result = execute_db(
            "INSERT INTO songs (title, album_id, artist_id, duration, genre) VALUES (?, ?, ?, ?, ?) RETURNING *",
            (title, album_id, artist_id, duration, genre)
        )
        return jsonify({'code': 201, 'data': result, 'message': '创建成功'}), 201
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500

@songs_bp.route('/<int:song_id>', methods=['PUT'])
def update_song(song_id):
    """更新歌曲"""
    try:
        data = request.get_json()
        title = data.get('title')
        artist_id = data.get('artist_id')

        if not title or not artist_id:
            return jsonify({'code': 400, 'message': '歌曲名称和歌手ID不能为空'}), 400

        album_id = data.get('album_id')
        duration = data.get('duration', 0)
        genre = data.get('genre', '')

        result = execute_db(
            "UPDATE songs SET title = ?, album_id = ?, artist_id = ?, duration = ?, genre = ? WHERE id = ? RETURNING *",
            (title, album_id, artist_id, duration, genre, song_id)
        )
        if result:
            return jsonify({'code': 200, 'data': result, 'message': '更新成功'})
        return jsonify({'code': 404, 'message': '歌曲不存在'}), 404
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500

@songs_bp.route('/<int:song_id>', methods=['DELETE'])
def delete_song(song_id):
    """删除歌曲"""
    try:
        song = query_db("SELECT id FROM songs WHERE id = ?", (song_id,), one=True)
        if not song:
            return jsonify({'code': 404, 'message': '歌曲不存在'}), 404

        execute_db("DELETE FROM songs WHERE id = ?", (song_id,))
        return jsonify({'code': 200, 'message': '删除成功'})
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500

@songs_bp.route('/<int:song_id>/play', methods=['POST'])
def play_song(song_id):
    """增加播放次数"""
    try:
        result = execute_db(
            "UPDATE songs SET play_count = play_count + 1 WHERE id = ? RETURNING play_count",
            (song_id,)
        )
        if result:
            return jsonify({'code': 200, 'data': result, 'message': 'success'})
        return jsonify({'code': 404, 'message': '歌曲不存在'}), 404
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500
