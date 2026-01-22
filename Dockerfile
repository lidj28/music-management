# 多阶段构建 Dockerfile for HuggingFace Spaces

# 阶段1: 构建前端
FROM node:18-alpine AS frontend-builder

WORKDIR /app/frontend

# 复制前端依赖文件
COPY frontend/package*.json ./

# 安装依赖
RUN npm install

# 复制前端源代码
COPY frontend/ ./

# 构建前端
RUN npm run build

# 阶段2: 设置后端和运行环境
FROM python:3.10-slim

WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# 复制后端依赖文件
COPY backend/requirements.txt ./

# 安装Python依赖
RUN pip install --no-cache-dir -r requirements.txt gunicorn

# 复制后端代码
COPY backend/ ./

# 从前端构建阶段复制构建产物
COPY --from=frontend-builder /app/frontend/dist ./static

# 创建上传目录
RUN mkdir -p uploads/music uploads/covers uploads/avatars

# 创建数据库目录
RUN mkdir -p data

# 复制启动脚本
COPY start.sh ./
RUN chmod +x start.sh

# 暴露HuggingFace Spaces标准端口
EXPOSE 7860

# 设置环境变量
ENV FLASK_APP=app.py
ENV PYTHONUNBUFFERED=1
ENV PORT=7860

# 启动应用
CMD ["./start.sh"]
