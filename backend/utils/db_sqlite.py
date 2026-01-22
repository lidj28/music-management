import sqlite3
import os

# SQLite 数据库文件路径
DB_PATH = 'music.db'

def get_db_connection():
    """获取 SQLite 数据库连接"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # 使查询结果返回字典形式
    return conn

def query_db(query, args=(), one=False):
    """查询数据库"""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(query, args)
        results = [dict(row) for row in cursor.fetchall()]
        return results[0] if one and results else results
    except Exception as e:
        print(f"数据库查询失败: {e}")
        return None
    finally:
        conn.close()

def execute_db(query, args=()):
    """执行数据库操作（增删改）"""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(query, args)
        conn.commit()

        # 如果是INSERT/UPDATE带RETURNING，返回结果
        if query.strip().upper().startswith(('INSERT', 'UPDATE')) and 'RETURNING' in query.upper():
            result = cursor.fetchone()
            return dict(result) if result else None
        return cursor.rowcount
    except Exception as e:
        conn.rollback()
        print(f"数据库操作失败: {e}")
        raise e
    finally:
        conn.close()

def init_db():
    """初始化数据库表"""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()

        # 读取并执行SQL脚本（适配SQLite语法）
        with open('init_db.sql', 'r', encoding='utf-8') as f:
            sql_script = f.read()

        # 替换PostgreSQL语法为SQLite语法
        sql_script = sql_script.replace('SERIAL', 'INTEGER PRIMARY KEY AUTOINCREMENT')
        sql_script = sql_script.replace('REFERENCES artists(id) ON DELETE CASCADE', 'REFERENCES artists(id)')
        sql_script = sql_script.replace('REFERENCES albums(id) ON DELETE SET NULL', 'REFERENCES albums(id)')
        sql_script = sql_script.replace('REFERENCES songs(id) ON DELETE CASCADE', 'REFERENCES songs(id)')
        sql_script = sql_script.replace('REFERENCES users(id) ON DELETE CASCADE', 'REFERENCES users(id)')
        sql_script = sql_script.replace('REFERENCES playlists(id) ON DELETE CASCADE', 'REFERENCES playlists(id)')

        # 执行SQL脚本
        cursor.executescript(sql_script)
        conn.commit()
        print("SQLite数据库初始化成功！")
    except Exception as e:
        conn.rollback()
        print(f"数据库初始化失败: {e}")
        raise e
    finally:
        conn.close()