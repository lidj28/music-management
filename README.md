---
title: Music Management System
emoji: 🎵
colorFrom: blue
colorTo: purple
sdk: docker
pinned: false
license: mit
app_port: 7860
---

# 🎵 音乐管理系统

基于 Vue 3 + Flask + openGauss 的完整音乐管理系统

## 🔑 默认管理员账号

- 用户名: `admin`
- 密码: `123456`

**⚠️ 首次登录后请立即修改密码！**

## 🚀 项目特性

- **前端**: Vue 3 + Element Plus + Pinia
- **后端**: Flask + JWT认证
- **数据库**: openGauss (PostgreSQL兼容)
- **功能**: 歌手管理、专辑管理、歌曲管理、播放列表、用户评论评分

## 📋 功能模块

### 核心功能
- [x] 歌手信息管理 (CRUD)
- [x] 专辑信息管理 (CRUD)
- [x] 歌曲信息管理 (CRUD)
- [x] 用户注册登录 (JWT)
- [x] 播放列表管理
- [x] 歌曲评论评分
- [x] 热门歌曲排行
- [x] 响应式界面设计

### 数据库设计
包含7个实体表：
- `artists` - 歌手表
- `albums` - 专辑表
- `songs` - 歌曲表
- `users` - 用户表
- `playlists` - 播放列表表
- `playlist_songs` - 播放列表歌曲关联表
- `comments` - 评论评分表

## 🛠️ 快速开始

### 环境要求
- Python 3.8+
- Node.js 16+
- openGauss 数据库

### 后端启动
```bash
cd backend
pip install -r requirements.txt
python app.py
```

### 前端启动
```bash
cd frontend
npm install
npm run dev
```

### 数据库初始化
```bash
# 先创建数据库 music_db
psql -U gaussdb -d music_db -f init_db.sql
```

## 📁 项目结构

```
music-management/
├── backend/                 # Flask后端
│   ├── app.py              # 主应用
│   ├── config.py           # 配置
│   ├── routes/             # API路由
│   ├── utils/              # 工具函数
│   ├── init_db.sql         # 数据库脚本
│   └── requirements.txt    # Python依赖
├── frontend/                # Vue前端
│   ├── src/
│   │   ├── api/           # API接口
│   │   ├── views/         # 页面组件
│   │   ├── router/        # 路由配置
│   │   └── store/         # 状态管理
│   ├── package.json
│   └── vite.config.js
└── README.md
```

## 🎯 API接口

| 模块 | 方法 | 路径 | 说明 |
|------|------|------|------|
| 歌手 | GET | /api/artists | 歌手列表 |
| 专辑 | GET | /api/albums | 专辑列表 |
| 歌曲 | GET | /api/songs | 歌曲列表 |
| 用户 | POST | /api/users/register | 用户注册 |
| 用户 | POST | /api/users/login | 用户登录 |
| 播放列表 | GET | /api/playlists | 播放列表 |
| 评论 | GET | /api/songs/{id}/comments | 歌曲评论 |

## 🖼️ 界面预览

- **首页**: 热门歌曲、歌手、专辑展示
- **歌手页**: 歌手列表和详情
- **专辑页**: 专辑列表和详情
- **歌曲页**: 歌曲列表和详情页
- **播放列表**: 个人播放列表管理
- **登录页**: 用户注册登录

## 📝 开发规范

1. **即时提交**: 每个功能完成后立即 git commit
2. **测试驱动**: 每次功能完成后进行测试
3. **分步实现**: 细化到每个功能的实现

## 👥 开发分工

- **后端开发**: Flask API + 数据库设计
- **前端开发**: Vue页面 + 组件设计
- **数据库设计**: ER图 + SQL脚本
- **测试联调**: 前后端集成测试

## 🔗 相关链接

- [openGauss官网](https://opengauss.org/zh/)
- [Vue 3文档](https://v3.vuejs.org/)
- [Flask文档](https://flask.palletsprojects.com/)

---

**© 2024 音乐管理系统 - 数据库课程设计**