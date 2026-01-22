"""
数据库连接工具 - openGauss/PostgreSQL 版本
"""
import os
import psycopg2
from psycopg2.extras import RealDictCursor
from config import Config

def get_db_connection():
    """获取 openGauss/PostgreSQL 数据库连接"""
    conn = psycopg2.connect(
        host=Config.DB_HOST,
        port=Config.DB_PORT,
        database=Config.DB_NAME,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD
    )
    return conn

def query_db(query, args=(), one=False):
    """查询数据库"""
    conn = get_db_connection()
    try:
        cursor = conn.cursor(cursor_factory=RealDictCursor)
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
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        cursor.execute(query, args)

        # 如果是INSERT/UPDATE带RETURNING，先获取结果再提交
        if query.strip().upper().startswith(('INSERT', 'UPDATE')) and 'RETURNING' in query.upper():
            result = cursor.fetchone()
            conn.commit()
            return dict(result) if result else None

        conn.commit()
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

        # 读取并执行SQL脚本
        sql_path = os.path.join(os.path.dirname(__file__), '..', 'init_db.sql')
        with open(sql_path, 'r', encoding='utf-8') as f:
            sql_script = f.read()

        cursor.execute(sql_script)
        conn.commit()
        print("openGauss数据库初始化成功！")
    except Exception as e:
        conn.rollback()
        print(f"数据库初始化失败: {e}")
        raise e
    finally:
        conn.close()
