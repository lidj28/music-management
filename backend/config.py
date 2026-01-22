"""
Flask 应用配置 - openGauss 版本
"""
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """基础配置"""
    SECRET_KEY = os.getenv('SECRET_KEY', 'music-management-secret-key-2024')

    # openGauss 数据库配置
    DB_HOST = os.getenv('DB_HOST', 'localhost')
    DB_PORT = os.getenv('DB_PORT', '5432')
    DB_NAME = os.getenv('DB_NAME', 'music_db')
    DB_USER = os.getenv('DB_USER', 'gaussdb')
    DB_PASSWORD = os.getenv('DB_PASSWORD', 'Gauss@123')

    # JWT配置
    JWT_EXPIRATION_HOURS = 24

class DevelopmentConfig(Config):
    """开发环境配置"""
    DEBUG = True

class ProductionConfig(Config):
    """生产环境配置"""
    DEBUG = False

# 配置映射
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
