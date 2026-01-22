"""
更新用户密码脚本
"""
from werkzeug.security import generate_password_hash
from utils.db import execute_db, query_db

def update_passwords():
    """更新所有测试用户的密码为 123456"""
    password_hash = generate_password_hash('123456')

    # 更新 admin 用户
    execute_db(
        "UPDATE users SET password = ?, is_admin = 1 WHERE username = ?",
        (password_hash, 'admin')
    )
    print(f"已更新 admin 密码为 123456")

    # 更新 testuser 用户
    execute_db(
        "UPDATE users SET password = ? WHERE username = ?",
        (password_hash, 'testuser')
    )
    print(f"已更新 testuser 密码为 123456")

    # 显示所有用户
    users = query_db("SELECT id, username, is_admin FROM users")
    print("\n当前用户列表:")
    for u in users:
        role = "管理员" if u.get('is_admin') else "普通用户"
        print(f"  ID: {u['id']}, 用户名: {u['username']}, 角色: {role}")

if __name__ == '__main__':
    update_passwords()
