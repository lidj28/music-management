<template>
  <div class="playlist-detail" v-if="playlist">
    <el-card class="info-card">
      <div class="playlist-header">
        <div class="icon">📋</div>
        <div class="playlist-info">
          <h1>{{ playlist.name }}</h1>
          <p class="creator">创建者: {{ playlist.username || '未知' }}</p>
          <p class="desc">{{ playlist.description || '暂无描述' }}</p>
          <p class="meta">
            <span>🎵 {{ playlist.songs?.length || 0 }}首歌曲</span>
            <span>{{ playlist.is_public ? '🌐 公开' : '🔒 私密' }}</span>
          </p>
        </div>
        <div class="actions" v-if="isOwner">
          <el-button type="primary" @click="showEdit = true">编辑</el-button>
          <el-popconfirm title="确定删除该播放列表?" @confirm="deletePlaylist">
            <template #reference>
              <el-button type="danger">删除</el-button>
            </template>
          </el-popconfirm>
        </div>
      </div>
    </el-card>

    <el-card>
      <template #header>
        <div class="section-header">
          <span>🎵 歌曲列表</span>
          <el-button v-if="isOwner" type="primary" size="small" @click="showAddSong = true">添加歌曲</el-button>
        </div>
      </template>
      <el-table :data="playlist.songs" stripe>
        <el-table-column type="index" width="50" />
        <el-table-column prop="title" label="歌曲名">
          <template #default="{ row }">
            <span class="link" @click="$router.push(`/songs/${row.id}`)">{{ row.title }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="artist_name" label="歌手">
          <template #default="{ row }">
            <span class="link" @click="$router.push(`/artists/${row.artist_id}`)">{{ row.artist_name }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="album_title" label="专辑" />
        <el-table-column label="时长" width="80">
          <template #default="{ row }">{{ formatDuration(row.duration) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="100" v-if="isOwner">
          <template #default="{ row }">
            <el-popconfirm title="从列表中移除?" @confirm="removeSong(row.id)">
              <template #reference>
                <el-button type="danger" size="small">移除</el-button>
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>
      <el-empty v-if="!playlist.songs?.length" description="暂无歌曲" />
    </el-card>

    <!-- 编辑对话框 -->
    <el-dialog v-model="showEdit" title="编辑播放列表" width="400px">
      <el-form :model="editForm" label-width="80px">
        <el-form-item label="名称">
          <el-input v-model="editForm.name" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="editForm.description" type="textarea" />
        </el-form-item>
        <el-form-item label="公开">
          <el-switch v-model="editForm.is_public" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showEdit = false">取消</el-button>
        <el-button type="primary" @click="updatePlaylist">保存</el-button>
      </template>
    </el-dialog>

    <!-- 添加歌曲对话框 -->
    <el-dialog v-model="showAddSong" title="添加歌曲" width="500px">
      <el-input v-model="searchKeyword" placeholder="搜索歌曲..." @input="searchSongs" />
      <el-table :data="searchResults" style="margin-top: 16px" max-height="300">
        <el-table-column prop="title" label="歌曲名" />
        <el-table-column prop="artist_name" label="歌手" width="120" />
        <el-table-column label="操作" width="80">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="addSong(row.id)">添加</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { playlistsApi, songsApi } from '../api'
import { useUserStore } from '../store/user'
import axios from 'axios'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()
const playlist = ref(null)

const showEdit = ref(false)
const showAddSong = ref(false)
const editForm = reactive({ name: '', description: '', is_public: true })
const searchKeyword = ref('')
const searchResults = ref([])

const isOwner = computed(() => {
  return userStore.user && playlist.value && playlist.value.user_id === userStore.user.id
})

const formatDuration = (s) => s ? `${Math.floor(s/60)}:${(s%60).toString().padStart(2,'0')}` : '0:00'

const fetchPlaylist = async () => {
  const res = await playlistsApi.getById(route.params.id)
  if (res.code === 200) {
    playlist.value = res.data
    editForm.name = res.data.name
    editForm.description = res.data.description || ''
    editForm.is_public = res.data.is_public
  }
}

const updatePlaylist = async () => {
  if (!editForm.name.trim()) {
    ElMessage.warning('请输入名称')
    return
  }
  const res = await axios.put(`/api/playlists/${route.params.id}`, editForm)
  if (res.data.code === 200) {
    ElMessage.success('更新成功')
    showEdit.value = false
    fetchPlaylist()
  } else {
    ElMessage.error(res.data.message || '更新失败')
  }
}

const deletePlaylist = async () => {
  const res = await playlistsApi.delete(route.params.id)
  if (res.code === 200) {
    ElMessage.success('删除成功')
    router.push('/playlists')
  } else {
    ElMessage.error(res.message || '删除失败')
  }
}

const searchSongs = async () => {
  if (!searchKeyword.value.trim()) {
    searchResults.value = []
    return
  }
  const res = await songsApi.getAll({ keyword: searchKeyword.value })
  if (res.code === 200) {
    searchResults.value = res.data || []
  }
}

const addSong = async (songId) => {
  const res = await playlistsApi.addSong(route.params.id, songId)
  if (res.code === 201) {
    ElMessage.success('添加成功')
    fetchPlaylist()
  } else {
    ElMessage.error(res.message || '添加失败')
  }
}

const removeSong = async (songId) => {
  const res = await playlistsApi.removeSong(route.params.id, songId)
  if (res.code === 200) {
    ElMessage.success('移除成功')
    fetchPlaylist()
  } else {
    ElMessage.error(res.message || '移除失败')
  }
}

onMounted(fetchPlaylist)
</script>

<style scoped>
.info-card { margin-bottom: 24px; }
.playlist-header { display: flex; gap: 24px; align-items: center; }
.icon { font-size: 80px; }
.playlist-info { flex: 1; }
.playlist-info h1 { margin: 0 0 8px 0; }
.playlist-info .creator { color: #667eea; margin: 0 0 8px 0; }
.playlist-info .desc { color: #606266; margin: 0 0 8px 0; }
.playlist-info .meta { color: #909399; margin: 0; }
.playlist-info .meta span { margin-right: 16px; }
.actions { display: flex; gap: 8px; }
.section-header { display: flex; justify-content: space-between; align-items: center; }
.link { color: #667eea; cursor: pointer; }
.link:hover { text-decoration: underline; }
</style>
