<template>
  <div class="song-detail" v-if="song">
    <el-card class="info-card">
      <div class="song-header">
        <div class="cover">🎵</div>
        <div class="song-info">
          <h1>{{ song.title }}</h1>
          <p class="artist" @click="$router.push(`/artists/${song.artist_id}`)">🎤 {{ song.artist_name }}</p>
          <p class="album" @click="$router.push(`/albums/${song.album_id}`)">💿 {{ song.album_title || '未知专辑' }}</p>
          <p class="meta">
            <span>🎼 {{ song.genre || '未知' }}</span>
            <span>⏱️ {{ formatDuration(song.duration) }}</span>
            <span>🔥 {{ formatCount(song.play_count) }}次播放</span>
          </p>
          <p class="rating">⭐ 评分: {{ song.avg_rating || 0 }} / 5</p>
        </div>
      </div>
    </el-card>

    <!-- 评论区 -->
    <el-card>
      <template #header>
        <div class="comment-header">
          <span>💬 评论 ({{ song.comments?.length || 0 }})</span>
        </div>
      </template>

      <!-- 发表评论 -->
      <div class="comment-form" v-if="userStore.isLoggedIn">
        <el-rate v-model="newComment.rating" />
        <el-input v-model="newComment.content" type="textarea" placeholder="说说你的感受..." :rows="2" />
        <el-button type="primary" @click="submitComment" :disabled="!newComment.rating">发表评论</el-button>
      </div>
      <el-alert v-else type="info" :closable="false" show-icon>
        <template #title>
          <span>请先 <router-link to="/login">登录</router-link> 后发表评论</span>
        </template>
      </el-alert>

      <!-- 评论列表 -->
      <div class="comment-list">
        <div class="comment-item" v-for="c in song.comments" :key="c.id">
          <div class="comment-user">
            <span class="avatar">👤</span>
            <span class="username">{{ c.username }}</span>
            <el-rate :model-value="c.rating" disabled size="small" />
            <el-popconfirm v-if="canDeleteComment(c)" title="确定删除该评论?" @confirm="deleteComment(c.id)">
              <template #reference>
                <el-button type="danger" size="small" style="margin-left: auto;">删除</el-button>
              </template>
            </el-popconfirm>
          </div>
          <p class="comment-content">{{ c.content }}</p>
          <p class="comment-time">{{ formatTimeStr(c.created_at) }}</p>
        </div>
        <el-empty v-if="!song.comments?.length" description="暂无评论" />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { songsApi, commentsApi } from '../api'
import { useUserStore } from '../store/user'

const route = useRoute()
const userStore = useUserStore()
const song = ref(null)
const newComment = reactive({ rating: 0, content: '' })

const isAdmin = computed(() => userStore.user?.is_admin === true || userStore.user?.is_admin === 1)

const canDeleteComment = (comment) => {
  if (!userStore.user) return false
  return comment.user_id === userStore.user.id || isAdmin.value
}

const formatDuration = (s) => s ? `${Math.floor(s/60)}:${(s%60).toString().padStart(2,'0')}` : '0:00'
const formatCount = (c) => c >= 10000 ? (c/10000).toFixed(1)+'万' : (c || 0)
const formatTimeStr = (t) => t ? new Date(t).toLocaleString('zh-CN') : ''

const fetchSong = async () => {
  const res = await songsApi.getById(route.params.id)
  if (res.code === 200) song.value = res.data
}

const submitComment = async () => {
  if (!newComment.rating) {
    ElMessage.warning('请先评分')
    return
  }
  const res = await commentsApi.create(route.params.id, newComment)
  if (res.code === 201) {
    ElMessage.success('评论成功')
    newComment.rating = 0
    newComment.content = ''
    fetchSong()
  } else {
    ElMessage.error(res.message || '评论失败')
  }
}

const deleteComment = async (commentId) => {
  const res = await commentsApi.delete(commentId)
  if (res.code === 200) {
    ElMessage.success('删除成功')
    fetchSong()
  } else {
    ElMessage.error(res.message || '删除失败')
  }
}

onMounted(fetchSong)
</script>

<style scoped>
.info-card { margin-bottom: 24px; }
.song-header { display: flex; gap: 24px; }
.cover { font-size: 120px; }
.song-info h1 { margin: 0 0 12px 0; }
.song-info .artist, .song-info .album { color: #667eea; cursor: pointer; margin: 0 0 8px 0; }
.song-info .meta { color: #909399; margin: 0 0 8px 0; }
.song-info .meta span { margin-right: 16px; }
.song-info .rating { color: #f7ba2a; font-weight: bold; margin: 0; }

.comment-form { margin-bottom: 24px; display: flex; flex-direction: column; gap: 12px; }
.comment-form .el-button { align-self: flex-end; }

.comment-item { padding: 16px 0; border-bottom: 1px solid #eee; }
.comment-item:last-child { border-bottom: none; }
.comment-user { display: flex; align-items: center; gap: 8px; margin-bottom: 8px; }
.comment-user .avatar { font-size: 24px; }
.comment-user .username { font-weight: bold; }
.comment-content { margin: 0 0 8px 0; color: #303133; }
.comment-time { margin: 0; font-size: 12px; color: #909399; }
</style>
