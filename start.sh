#!/bin/bash

# 初始化数据库
echo "Initializing database..."
python init_db.py

# 创建默认管理员账号（如果不存在）
echo "Setting up admin account..."
python -c "
from utils.db import query_db, execute_db
from werkzeug.security import generate_password_hash

# 检查是否已有管理员
admin = query_db('SELECT * FROM users WHERE username = ?', ('admin',), one=True)
if not admin:
    hashed_password = generate_password_hash('123456')
    execute_db(
        'INSERT INTO users (username, email, password, is_admin) VALUES (?, ?, ?, ?)',
        ('admin', 'admin@example.com', hashed_password, 1)
    )
    print('Admin account created: username=admin, password=123456')
else:
    print('Admin account already exists')
"

# 启动应用
echo "Starting application on port ${PORT:-7860}..."
exec gunicorn --bind 0.0.0.0:${PORT:-7860} --workers 2 --timeout 120 app:app
