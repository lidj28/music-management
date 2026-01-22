-- =====================================================
-- 音乐管理系统 - 数据库初始化脚本
-- 适用于 openGauss (PostgreSQL 兼容)
-- =====================================================

-- 1. 歌手表 (artists)
CREATE TABLE IF NOT EXISTS artists (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    avatar VARCHAR(255) DEFAULT '',
    bio TEXT DEFAULT '',
    country VARCHAR(50) DEFAULT '',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. 专辑表 (albums)
CREATE TABLE IF NOT EXISTS albums (
    id SERIAL PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    artist_id INTEGER REFERENCES artists(id) ON DELETE CASCADE,
    cover VARCHAR(255) DEFAULT '',
    release_date DATE,
    description TEXT DEFAULT '',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 3. 歌曲表 (songs)
CREATE TABLE IF NOT EXISTS songs (
    id SERIAL PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    album_id INTEGER REFERENCES albums(id) ON DELETE SET NULL,
    artist_id INTEGER REFERENCES artists(id) ON DELETE CASCADE,
    duration INTEGER DEFAULT 0,
    genre VARCHAR(50) DEFAULT '',
    play_count INTEGER DEFAULT 0,
    file_path VARCHAR(500) DEFAULT '',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 4. 用户表 (users)
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    email VARCHAR(100) DEFAULT '',
    avatar VARCHAR(255) DEFAULT '',
    is_admin BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 5. 播放列表表 (playlists)
CREATE TABLE IF NOT EXISTS playlists (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    description TEXT DEFAULT '',
    is_public BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 6. 播放列表歌曲关联表 (playlist_songs)
CREATE TABLE IF NOT EXISTS playlist_songs (
    id SERIAL PRIMARY KEY,
    playlist_id INTEGER REFERENCES playlists(id) ON DELETE CASCADE,
    song_id INTEGER REFERENCES songs(id) ON DELETE CASCADE,
    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(playlist_id, song_id)
);

-- 7. 评论评分表 (comments)
CREATE TABLE IF NOT EXISTS comments (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    song_id INTEGER REFERENCES songs(id) ON DELETE CASCADE,
    content TEXT DEFAULT '',
    rating INTEGER CHECK (rating >= 1 AND rating <= 5),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 创建索引以提高查询性能
CREATE INDEX IF NOT EXISTS idx_albums_artist ON albums(artist_id);
CREATE INDEX IF NOT EXISTS idx_songs_album ON songs(album_id);
CREATE INDEX IF NOT EXISTS idx_songs_artist ON songs(artist_id);
CREATE INDEX IF NOT EXISTS idx_songs_play_count ON songs(play_count DESC);
CREATE INDEX IF NOT EXISTS idx_playlists_user ON playlists(user_id);
CREATE INDEX IF NOT EXISTS idx_playlist_songs_playlist ON playlist_songs(playlist_id);
CREATE INDEX IF NOT EXISTS idx_comments_song ON comments(song_id);
CREATE INDEX IF NOT EXISTS idx_comments_user ON comments(user_id);

-- =====================================================
-- 插入测试数据
-- =====================================================

-- 插入歌手
INSERT INTO artists (name, avatar, bio, country) VALUES
('周杰伦', 'https://example.com/jay.jpg', '华语流行音乐天王，创作型歌手', '中国台湾'),
('Taylor Swift', 'https://example.com/taylor.jpg', '美国创作型歌手，格莱美奖得主', '美国'),
('林俊杰', 'https://example.com/jj.jpg', '新加坡创作型歌手', '新加坡'),
('Adele', 'https://example.com/adele.jpg', '英国灵魂乐歌手', '英国'),
('邓紫棋', 'https://example.com/gem.jpg', '华语创作型女歌手', '中国香港')
ON CONFLICT DO NOTHING;

-- 插入专辑
INSERT INTO albums (title, artist_id, cover, release_date, description) VALUES
('范特西', 1, 'https://example.com/fantasy.jpg', '2001-09-14', '周杰伦第二张录音室专辑'),
('叶惠美', 1, 'https://example.com/yehui.jpg', '2003-07-31', '周杰伦第四张录音室专辑'),
('1989', 2, 'https://example.com/1989.jpg', '2014-10-27', 'Taylor Swift第五张录音室专辑'),
('她说', 3, 'https://example.com/tashuo.jpg', '2010-12-08', '林俊杰第八张个人专辑'),
('25', 4, 'https://example.com/25.jpg', '2015-11-20', 'Adele第三张录音室专辑')
ON CONFLICT DO NOTHING;

-- 插入歌曲
INSERT INTO songs (title, album_id, artist_id, duration, genre, play_count) VALUES
('双截棍', 1, 1, 193, '嘻哈', 1500000),
('简单爱', 1, 1, 270, '流行', 2000000),
('爱在西元前', 1, 1, 220, '流行', 1200000),
('晴天', 2, 1, 269, '流行', 3000000),
('以父之名', 2, 1, 340, '说唱', 1800000),
('Shake It Off', 3, 2, 219, 'Pop', 2500000),
('Blank Space', 3, 2, 231, 'Pop', 2200000),
('她说', 4, 3, 295, '抒情', 1600000),
('学不会', 4, 3, 278, '抒情', 1400000),
('Hello', 5, 4, 295, 'Soul', 2800000)
ON CONFLICT DO NOTHING;

-- 插入测试用户 (密码: 123456)
INSERT INTO users (username, password, email, is_admin) VALUES
('admin', 'pbkdf2:sha256:600000$Yu0mPtdtLVaaIoLX$8358685c7f8bf18aa4649b66a002a75d7894cd00a674ed2c729f4d7b338e1cc5', 'admin@music.com', TRUE),
('testuser', 'pbkdf2:sha256:600000$Yu0mPtdtLVaaIoLX$8358685c7f8bf18aa4649b66a002a75d7894cd00a674ed2c729f4d7b338e1cc5', 'test@music.com', FALSE)
ON CONFLICT DO NOTHING;

-- 插入播放列表
INSERT INTO playlists (name, user_id, description, is_public) VALUES
('我喜欢的音乐', 1, '收藏的歌曲', TRUE),
('华语经典', 1, '华语经典歌曲合集', TRUE),
('英文精选', 2, '英文歌曲精选', TRUE)
ON CONFLICT DO NOTHING;

-- 插入播放列表歌曲关联
INSERT INTO playlist_songs (playlist_id, song_id) VALUES
(1, 1), (1, 4), (1, 10),
(2, 1), (2, 2), (2, 3), (2, 4), (2, 5), (2, 8), (2, 9),
(3, 6), (3, 7), (3, 10)
ON CONFLICT DO NOTHING;

-- 插入评论
INSERT INTO comments (user_id, song_id, content, rating) VALUES
(1, 4, '晴天真的太好听了，永远的经典！', 5),
(2, 4, '每次听都会想起青春', 5),
(1, 10, 'Adele的声音太有感染力了', 5),
(2, 1, '双截棍的节奏太带感了', 4)
ON CONFLICT DO NOTHING;
