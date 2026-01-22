<template>
  <div class="dashboard">
    <div class="welcome-banner">
      <div class="banner-content">
        <h1>欢迎回来，{{ userStore.user?.username || '音乐爱好者' }} 👋</h1>
        <p>准备好聆听今天的旋律了吗？</p>
      </div>
      <div class="banner-decoration">🎵</div>
    </div>

    <!-- Stats Cards -->
    <div class="stats-grid">
      <div class="stat-card blue" @click="$router.push('/songs')">
        <div class="stat-icon"><el-icon><Headset /></el-icon></div>
        <div class="stat-info">
          <div class="stat-value">{{ totalSongs }}</div>
          <div class="stat-label">总歌曲数</div>
        </div>
      </div>
      <div class="stat-card purple" @click="$router.push('/albums')">
        <div class="stat-icon"><el-icon><Headset /></el-icon></div>
        <div class="stat-info">
          <div class="stat-value">{{ totalAlbums }}</div>
          <div class="stat-label">专辑收藏</div>
        </div>
      </div>
      <div class="stat-card pink" @click="$router.push('/artists')">
        <div class="stat-icon"><el-icon><Mic /></el-icon></div>
        <div class="stat-info">
          <div class="stat-value">{{ totalArtists }}</div>
          <div class="stat-label">关注歌手</div>
        </div>
      </div>
      <div class="stat-card orange" @click="$router.push('/playlists')">
        <div class="stat-icon"><el-icon><Collection /></el-icon></div>
        <div class="stat-info">
          <div class="stat-value">{{ totalPlaylists }}</div>
          <div class="stat-label">我的歌单</div>
        </div>
      </div>
    </div>

    <div class="content-grid">
      <!-- Hot Songs -->
      <div class="section-card">
        <div class="section-header">
          <h3>🔥 热门推荐</h3>
          <el-button link type="primary" @click="$router.push('/songs')">查看全部</el-button>
        </div>
        <div class="song-list">
          <div v-for="(song, index) in hotSongs" :key="song.id" class="song-item" @click="$router.push(`/songs/${song.id}`)">
            <div class="song-rank" :class="{ 'top-3': index < 3 }">{{ index + 1 }}</div>
            <div class="song-info">
              <div class="song-title">{{ song.title }}</div>
              <div class="song-artist">{{ song.artist_name }}</div>
            </div>
            <div class="song-meta">
              <el-icon><VideoPlay /></el-icon>
              <span>{{ formatCount(song.play_count) }}</span>
            </div>
          </div>
        </div>
      </div>

      <!-- New Albums -->
      <div class="section-card">
        <div class="section-header">
          <h3>💿 最新专辑</h3>
          <el-button link type="primary" @click="$router.push('/albums')">查看全部</el-button>
        </div>
        <div class="album-grid">
          <div v-for="album in albums" :key="album.id" class="album-item" @click="$router.push(`/albums/${album.id}`)">
            <div class="album-cover">
              <span class="cover-icon">💿</span>
              <div class="album-overlay">
                <el-icon><VideoPlay /></el-icon>
              </div>
            </div>
            <div class="album-info">
              <div class="album-title">{{ album.title }}</div>
              <div class="album-artist">{{ album.artist_name }}</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { songsApi, artistsApi, albumsApi, playlistsApi } from '../api' // Added playlistsApi
import { useUserStore } from '../store/user'
import { Headset, Mic, Collection, VideoPlay } from '@element-plus/icons-vue'

const userStore = useUserStore()

const hotSongs = ref([])
const albums = ref([])
const totalSongs = ref(0)
const totalAlbums = ref(0)
const totalArtists = ref(0)
const totalPlaylists = ref(0)

const formatCount = (c) => c >= 10000 ? (c/10000).toFixed(1)+'万' : c

onMounted(async () => {
  try {
    const [songsRes, artistsRes, albumsRes] = await Promise.all([
      songsApi.getAll({ per_page: 6, sort: 'play_count' }),
      artistsApi.getAll({ per_page: 1 }),
      albumsApi.getAll({ per_page: 4 })
    ])

    if (songsRes.success !== false) {
      hotSongs.value = songsRes.data || []
      totalSongs.value = songsRes.total || 0
    }
    if (artistsRes.success !== false) totalArtists.value = artistsRes.total || 0
    if (albumsRes.success !== false) {
      albums.value = albumsRes.data || []
      totalAlbums.value = albumsRes.total || 0
    }

    // 获取当前用户的播放列表数量
    if (userStore.isLoggedIn) {
      const playlistsRes = await playlistsApi.getMy()
      if (playlistsRes.success !== false) {
        totalPlaylists.value = playlistsRes.data?.length || 0
      }
    }
  } catch (e) {
    console.error('Failed to load dashboard data', e)
  }
})
</script>

<style scoped>
.dashboard {
  padding-bottom: 40px;
}

/* Banner */
.welcome-banner {
  background: linear-gradient(135deg, var(--primary-color), var(--secondary-color));
  border-radius: var(--radius-lg);
  padding: 40px;
  color: white;
  position: relative;
  overflow: hidden;
  margin-bottom: 32px;
  box-shadow: var(--shadow-md);
}

.banner-content {
  position: relative;
  z-index: 1;
}

.welcome-banner h1 {
  font-size: 28px;
  margin-bottom: 12px;
  font-weight: 700;
}

.welcome-banner p {
  font-size: 16px;
  opacity: 0.9;
}

.banner-decoration {
  position: absolute;
  right: -20px;
  bottom: -40px;
  font-size: 180px;
  opacity: 0.15;
  transform: rotate(-15deg);
  pointer-events: none;
}

/* Stats Grid */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 24px;
  margin-bottom: 32px;
}

.stat-card {
  background: white;
  border-radius: var(--radius-lg);
  padding: 24px;
  display: flex;
  align-items: center;
  border: 1px solid var(--border-color);
  transition: all 0.3s ease;
  cursor: pointer;
  box-shadow: var(--shadow-sm);
}

.stat-card:hover {
  transform: translateY(-4px);
  box-shadow: var(--shadow-md);
}

.stat-icon {
  width: 56px;
  height: 56px;
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  margin-right: 20px;
  transition: transform 0.3s ease;
}

.stat-card:hover .stat-icon {
  transform: scale(1.1) rotate(5deg);
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 24px;
  font-weight: 700;
  color: var(--text-main);
  line-height: 1.2;
}

.stat-label {
  font-size: 14px;
  color: var(--text-secondary);
  margin-top: 4px;
}

.stat-card.blue .stat-icon { background: #eff6ff; color: #3b82f6; }
.stat-card.purple .stat-icon { background: #f5f3ff; color: #8b5cf6; }
.stat-card.pink .stat-icon { background: #fdf2f8; color: #ec4899; }
.stat-card.orange .stat-icon { background: #fff7ed; color: #f97316; }

/* Content Grid */
.content-grid {
  display: grid;
  grid-template-columns: 1.5fr 1fr;
  gap: 24px;
}

@media (max-width: 900px) {
  .content-grid {
    grid-template-columns: 1fr;
  }
}

.section-card {
  background: white;
  border-radius: var(--radius-lg);
  border: 1px solid var(--border-color);
  padding: 24px;
  box-shadow: var(--shadow-sm);
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.section-header h3 {
  font-size: 18px;
  font-weight: 600;
  color: var(--text-main);
}

/* Song List */
.song-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.song-item {
  display: flex;
  align-items: center;
  padding: 12px;
  border-radius: var(--radius-md);
  cursor: pointer;
  transition: background 0.2s;
}

.song-item:hover {
  background-color: var(--bg-color);
}

.song-rank {
  width: 28px;
  font-size: 16px;
  font-weight: 600;
  color: var(--text-secondary);
  text-align: center;
  margin-right: 16px;
}

.song-rank.top-3 {
  color: var(--primary-color);
}

.song-info {
  flex: 1;
}

.song-title {
  font-weight: 500;
  color: var(--text-main);
  margin-bottom: 4px;
}

.song-artist {
  font-size: 12px;
  color: var(--text-secondary);
}

.song-meta {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: var(--text-secondary);
}

/* Album Grid */
.album-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 16px;
}

.album-item {
  cursor: pointer;
  group: hover;
}

.album-cover {
  background: var(--bg-color);
  aspect-ratio: 1;
  border-radius: var(--radius-md);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 32px;
  margin-bottom: 12px;
  position: relative;
  overflow: hidden;
}

.album-overlay {
  position: absolute;
  inset: 0;
  background: rgba(0, 0, 0, 0.4);
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0;
  transition: opacity 0.3s;
  color: white;
  font-size: 32px;
}

.album-item:hover .album-overlay {
  opacity: 1;
}

.album-title {
  font-size: 14px;
  font-weight: 500;
  color: var(--text-main);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  margin-bottom: 4px;
}

.album-artist {
  font-size: 12px;
  color: var(--text-secondary);
}
</style>
