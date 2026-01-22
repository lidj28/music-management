"""
文件上传 API 路由
"""
import os
import uuid
from flask import Blueprint, request, jsonify
import jwt
from utils.db import query_db, execute_db
from config import Config

upload_bp = Blueprint('upload', __name__)

# 允许的文件扩展名
ALLOWED_EXTENSIONS = {'.mp3', '.wav', '.ogg', '.flac', '.aac', '.m4a'}

# 音频文件魔数签名 (文件头部特征)
AUDIO_SIGNATURES = [
    (b'\xff\xfb', 'mp3'),      # MP3 (MPEG Audio Layer 3)
    (b'\xff\xfa', 'mp3'),      # MP3
    (b'\xff\xf3', 'mp3'),      # MP3
    (b'\xff\xf2', 'mp3'),      # MP3
    (b'ID3', 'mp3'),           # MP3 with ID3 tag
    (b'RIFF', 'wav'),          # WAV
    (b'OggS', 'ogg'),          # OGG
    (b'fLaC', 'flac'),         # FLAC
]

# 危险文件签名
DANGEROUS_SIGNATURES = [
    b'MZ',              # Windows可执行文件 (EXE, DLL)
    b'\x7fELF',         # Linux可执行文件
    b'#!/',             # Shell脚本
    b'<?php',           # PHP代码
    b'<script',         # JavaScript
    b'<html',           # HTML
    b'<%',              # ASP代码
]

# 最大文件大小 (50MB)
MAX_FILE_SIZE = 50 * 1024 * 1024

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

def is_safe_audio_file(file_path):
    """
    检查文件是否是安全的音频文件
    通过检查文件头部签名来验证文件类型
    """
    try:
        with open(file_path, 'rb') as f:
            header = f.read(8192)  # 读取前8KB

            # 检查是否包含危险文件特征
            header_lower = header.lower()
            for sig in DANGEROUS_SIGNATURES:
                sig_lower = sig.lower() if isinstance(sig, bytes) else sig
                if sig_lower in header_lower:
                    return False, "检测到可疑文件内容"

            # 检查是否是有效的音频文件
            is_audio = False
            for sig, fmt in AUDIO_SIGNATURES:
                if header.startswith(sig):
                    is_audio = True
                    break

            # 对于 M4A/AAC 文件，检查 ftyp box
            if not is_audio and len(header) >= 12:
                if header[4:8] == b'ftyp':
                    is_audio = True

            # 如果无法通过签名识别，但扩展名正确，也允许（某些音频格式签名复杂）
            ext = os.path.splitext(file_path)[1].lower()
            if not is_audio and ext in ALLOWED_EXTENSIONS:
                # 额外检查：确保不是文本文件或脚本
                try:
                    # 尝试解码为文本，如果成功且包含代码特征则拒绝
                    text_content = header[:1024].decode('utf-8', errors='ignore')
                    code_indicators = ['function', 'import ', 'class ', 'def ', '<?', '<%', '<script', '<html']
                    for indicator in code_indicators:
                        if indicator.lower() in text_content.lower():
                            return False, "检测到可疑代码内容"
                except:
                    pass
                is_audio = True  # 扩展名正确且无危险特征

            if not is_audio:
                return False, "无法识别的音频格式"

        return True, "文件安全"
    except Exception as e:
        return False, f"文件检测失败: {str(e)}"

def get_upload_folder():
    """获取上传文件夹路径"""
    upload_folder = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'uploads', 'music')
    os.makedirs(upload_folder, exist_ok=True)
    return upload_folder

@upload_bp.route('/music', methods=['POST'])
def upload_music():
    """上传音乐文件"""
    try:
        user_id = get_current_user_id()
        if not user_id:
            return jsonify({'code': 401, 'message': '请先登录'}), 401

        if 'file' not in request.files:
            return jsonify({'code': 400, 'message': '没有上传文件'}), 400

        file = request.files['file']
        if file.filename == '':
            return jsonify({'code': 400, 'message': '没有选择文件'}), 400

        # 检查文件扩展名
        ext = os.path.splitext(file.filename)[1].lower()
        if ext not in ALLOWED_EXTENSIONS:
            return jsonify({'code': 400, 'message': f'不支持的文件格式，仅支持: {", ".join(ALLOWED_EXTENSIONS)}'}), 400

        # 检查文件大小
        file.seek(0, 2)  # 移动到文件末尾
        file_size = file.tell()
        file.seek(0)  # 重置到文件开头

        if file_size > MAX_FILE_SIZE:
            return jsonify({'code': 400, 'message': f'文件过大，最大支持 {MAX_FILE_SIZE // (1024*1024)}MB'}), 400

        # 生成安全的文件名
        safe_filename = f"{uuid.uuid4().hex}{ext}"
        upload_folder = get_upload_folder()
        file_path = os.path.join(upload_folder, safe_filename)

        # 保存文件
        file.save(file_path)

        # 安全检查
        is_safe, message = is_safe_audio_file(file_path)
        if not is_safe:
            # 删除不安全的文件
            os.remove(file_path)
            return jsonify({'code': 400, 'message': f'文件安全检查失败: {message}'}), 400

        # 返回文件路径
        relative_path = f"/uploads/music/{safe_filename}"
        return jsonify({
            'code': 200,
            'data': {
                'file_path': relative_path,
                'original_name': file.filename
            },
            'message': '上传成功'
        })

    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500

@upload_bp.route('/music/<int:song_id>', methods=['POST'])
def upload_music_for_song(song_id):
    """为指定歌曲上传音乐文件"""
    try:
        user_id = get_current_user_id()
        if not user_id:
            return jsonify({'code': 401, 'message': '请先登录'}), 401

        # 检查歌曲是否存在
        song = query_db("SELECT * FROM songs WHERE id = ?", (song_id,), one=True)
        if not song:
            return jsonify({'code': 404, 'message': '歌曲不存在'}), 404

        if 'file' not in request.files:
            return jsonify({'code': 400, 'message': '没有上传文件'}), 400

        file = request.files['file']
        if file.filename == '':
            return jsonify({'code': 400, 'message': '没有选择文件'}), 400

        # 检查文件扩展名
        ext = os.path.splitext(file.filename)[1].lower()
        if ext not in ALLOWED_EXTENSIONS:
            return jsonify({'code': 400, 'message': f'不支持的文件格式，仅支持: {", ".join(ALLOWED_EXTENSIONS)}'}), 400

        # 检查文件大小
        file.seek(0, 2)
        file_size = file.tell()
        file.seek(0)

        if file_size > MAX_FILE_SIZE:
            return jsonify({'code': 400, 'message': f'文件过大，最大支持 {MAX_FILE_SIZE // (1024*1024)}MB'}), 400

        # 生成安全的文件名
        safe_filename = f"{uuid.uuid4().hex}{ext}"
        upload_folder = get_upload_folder()
        file_path = os.path.join(upload_folder, safe_filename)

        # 保存文件
        file.save(file_path)

        # 安全检查
        is_safe, message = is_safe_audio_file(file_path)
        if not is_safe:
            os.remove(file_path)
            return jsonify({'code': 400, 'message': f'文件安全检查失败: {message}'}), 400

        # 删除旧文件（如果存在）
        if song.get('file_path'):
            old_file = os.path.join(os.path.dirname(os.path.dirname(__file__)), song['file_path'].lstrip('/'))
            if os.path.exists(old_file):
                try:
                    os.remove(old_file)
                except:
                    pass

        # 更新数据库
        relative_path = f"/uploads/music/{safe_filename}"
        execute_db(
            "UPDATE songs SET file_path = ? WHERE id = ?",
            (relative_path, song_id)
        )

        return jsonify({
            'code': 200,
            'data': {
                'file_path': relative_path,
                'song_id': song_id
            },
            'message': '上传成功'
        })

    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500
