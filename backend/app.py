"""
音乐管理系统 - Flask 后端主应用
"""
import os
from flask import Flask, jsonify, send_from_directory, request
from flask_cors import CORS
from config import config

# 静态文件目录
STATIC_FOLDER = os.path.join(os.path.dirname(__file__), 'static')

# 导入路由
from routes.artists import artists_bp
from routes.albums import albums_bp
from routes.songs import songs_bp
from routes.users import users_bp
from routes.playlists import playlists_bp
from routes.comments import comments_bp
from routes.admin import admin_bp

def create_app(config_name='default'):
    """应用工厂函数"""
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB

    # 启用CORS
    CORS(app, resources={r"/api/*": {"origins": "*"}, r"/uploads/*": {"origins": "*"}})

    # 注册路由蓝图
    app.register_blueprint(artists_bp, url_prefix='/api/artists')
    app.register_blueprint(albums_bp, url_prefix='/api/albums')
    app.register_blueprint(songs_bp, url_prefix='/api/songs')
    app.register_blueprint(users_bp, url_prefix='/api/users')
    app.register_blueprint(playlists_bp, url_prefix='/api/playlists')
    app.register_blueprint(comments_bp, url_prefix='/api')
    app.register_blueprint(admin_bp, url_prefix='/api/admin')

    # 前端静态文件服务 (用于生产环境部署)
    @app.route('/', defaults={'path': ''})
    @app.route('/<path:path>')
    def serve_frontend(path):
        # 如果是API请求，跳过
        if path.startswith('api/') or path.startswith('uploads/'):
            return jsonify({'code': 404, 'message': '接口不存在'}), 404

        # 检查静态文件目录是否存在
        if os.path.exists(STATIC_FOLDER):
            # 如果请求的是具体文件且存在
            if path and os.path.exists(os.path.join(STATIC_FOLDER, path)):
                return send_from_directory(STATIC_FOLDER, path)
            # 否则返回index.html (SPA路由)
            if os.path.exists(os.path.join(STATIC_FOLDER, 'index.html')):
                return send_from_directory(STATIC_FOLDER, 'index.html')

        # 如果没有静态文件，返回API信息
        return jsonify({
            'name': '音乐管理系统 API',
            'version': '1.0.0',
            'endpoints': {
                'artists': '/api/artists',
                'albums': '/api/albums',
                'songs': '/api/songs',
                'users': '/api/users',
                'playlists': '/api/playlists',
                'comments': '/api/songs/<id>/comments',
                'upload': '/api/upload/music'
            }
        })

    # 错误处理
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'code': 404, 'message': '接口不存在'}), 404

    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({'code': 500, 'message': '服务器内部错误'}), 500

    return app

# 创建应用实例
app = create_app()

if __name__ == '__main__':
    print("="*50)
    print("Music Management System Backend Starting...")
    print("="*50)
    print("API: http://localhost:5000")
    print("="*50)
    app.run(host='0.0.0.0', port=5000, debug=True)
