"""
数据库初始化脚本 - openGauss 版本
"""
import os
import sys

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils.db import init_db

if __name__ == '__main__':
    print("正在初始化 openGauss 数据库...")
    try:
        init_db()
        print("数据库初始化完成！")
    except Exception as e:
        print(f"初始化失败: {e}")
        sys.exit(1)
