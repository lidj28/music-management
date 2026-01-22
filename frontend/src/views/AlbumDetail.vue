<template>
  <div class="album-detail" v-if="album">
    <el-card class="info-card">
      <div class="album-header">
        <div class="cover">💿</div>
        <div class="album-info">
          <h1>{{ album.title }}</h1>
          <p class="artist" @click="$router.push(`/artists/${album.artist_id}`)">🎤 {{ album.artist_name }}</p>
          <p class="date">📅 发行日期: {{ album.release_date || '未知' }}</p>
          <p class="desc">{{ album.description || '暂无简介' }}</p>
        </div>
        <div class="album-actions">
          <el-button type="primary" @click="showEditAlbum = true">编辑专辑</el-button>
          <el-popconfirm title="确定删除该专辑？删除后相关歌曲也会被删除" @confirm="deleteAlbum">
            <template #reference>
              <el-button type="danger">删除专辑</el-button>
            </template>
          </el-popconfirm>
        </div>
      </div>
    </el-card>

    <el-card>
      <template #header>
        <div class="section-header">
          <span>🎵 歌曲列表 ({{ album.songs?.length || 0 }})</span>
          <el-button type="primary" size="small" @click="showAddSong = true">添加歌曲</el-button>
        </div>
      </template>
      <el-table :data="album.songs" stripe>
        <el-table-column type="index" width="50" />
        <el-table-column prop="title" label="歌曲名" />
        <el-table-column prop="genre" label="流派" width="100" />
        <el-table-column label="时长" width="80">
          <template #default="{ row }">{{ formatDuration(row.duration) }}</template>
        </el-table-column>
        <el-table-column label="播放" width="100">
          <template #default="{ row }">{{ formatCount(row.play_count) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="200">
          <template #default="{ row }">
            <el-button size="small" @click="$router.push(`/songs/${row.id}`)">详情</el-button>
            <el-button size="small" type="primary" @click="openEditSong(row)">编辑</el-button>
            <el-popconfirm title="确定删除该歌曲?" @confirm="deleteSong(row.id)">
              <template #reference>
                <el-button type="danger" size="small">删除</el-button>
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>
      <el-empty v-if="!album.songs?.length" description="暂无歌曲" />
    </el-card>

    <!-- 编辑专辑对话框 -->
    <el-dialog v-model="showEditAlbum" title="编辑专辑" width="500px">
      <el-form :model="editAlbumForm" label-width="80px">
        <el-form-item label="专辑名">
          <el-input v-model="editAlbumForm.title" placeholder="请输入专辑名" />
        </el-form-item>
        <el-form-item label="发行日期">
          <el-date-picker v-model="editAlbumForm.release_date" type="date" placeholder="选择日期" value-format="YYYY-MM-DD" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="editAlbumForm.description" type="textarea" placeholder="专辑描述" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showEditAlbum = false">取消</el-button>
        <el-button type="primary" @click="updateAlbum">保存</el-button>
      </template>
    </el-dialog>

    <!-- 添加歌曲对话框 -->
    <el-dialog v-model="showAddSong" title="添加歌曲" width="500px">
      <el-form :model="songForm" label-width="80px">
        <el-form-item label="歌曲名">
          <el-input v-model="songForm.title" placeholder="请输入歌曲名" />
        </el-form-item>
        <el-form-item label="时长(秒)">
          <el-input-number v-model="songForm.duration" :min="0" />
        </el-form-item>
        <el-form-item label="流派">
          <el-input v-model="songForm.genre" placeholder="如：流行、摇滚" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAddSong = false">取消</el-button>
        <el-button type="primary" @click="addSong">添加</el-button>
      </template>
    </el-dialog>

    <!-- 编辑歌曲对话框 -->
    <el-dialog v-model="showEditSong" title="编辑歌曲" width="500px">
      <el-form :model="editSongForm" label-width="80px">
        <el-form-item label="歌曲名">
          <el-input v-model="editSongForm.title" placeholder="请输入歌曲名" />
        </el-form-item>
        <el-form-item label="时长(秒)">
          <el-input-number v-model="editSongForm.duration" :min="0" />
        </el-form-item>
        <el-form-item label="流派">
          <el-input v-model="editSongForm.genre" placeholder="如：流行、摇滚" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showEditSong = false">取消</el-button>
        <el-button type="primary" @click="updateSong">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { albumsApi, songsApi } from '../api'
import { ElMessage } from 'element-plus'
import axios from 'axios'

const route = useRoute()
const router = useRouter()
const album = ref(null)

const showEditAlbum = ref(false)
const showAddSong = ref(false)
const showEditSong = ref(false)

const editAlbumForm = reactive({ title: '', release_date: '', description: '' })
const songForm = reactive({ title: '', duration: 180, genre: '' })
const editSongForm = reactive({ id: null, title: '', duration: 180, genre: '' })

const formatDuration = (s) => `${Math.floor(s/60)}:${(s%60).toString().padStart(2,'0')}`
const formatCount = (c) => c >= 10000 ? (c/10000).toFixed(1)+'万' : c

const fetchAlbum = async () => {
  const res = await albumsApi.getById(route.params.id)
  if (res.code === 200) {
    album.value = res.data
    // 同步编辑表单
    editAlbumForm.title = res.data.title
    editAlbumForm.release_date = res.data.release_date || ''
    editAlbumForm.description = res.data.description || ''
  }
}

const updateAlbum = async () => {
  if (!editAlbumForm.title.trim()) {
    ElMessage.warning('请输入专辑名')
    return
  }
  const res = await albumsApi.update(route.params.id, editAlbumForm)
  if (res.code === 200) {
    ElMessage.success('更新成功')
    showEditAlbum.value = false
    fetchAlbum()
  } else {
    ElMessage.error(res.message || '更新失败')
  }
}

const deleteAlbum = async () => {
  const res = await axios.delete(`/api/admin/albums/${route.params.id}`)
  if (res.data.code === 200) {
    ElMessage.success('删除成功')
    router.push('/albums')
  } else {
    ElMessage.error(res.data.message || '删除失败')
  }
}

const addSong = async () => {
  if (!songForm.title.trim()) {
    ElMessage.warning('请输入歌曲名')
    return
  }
  const res = await axios.post('/api/admin/batch/songs', {
    songs: [{
      title: songForm.title,
      artist_id: album.value.artist_id,
      album_id: parseInt(route.params.id),
      duration: songForm.duration,
      genre: songForm.genre
    }]
  })
  if (res.data.code === 201) {
    ElMessage.success('添加成功')
    showAddSong.value = false
    songForm.title = ''
    songForm.duration = 180
    songForm.genre = ''
    fetchAlbum()
  } else {
    ElMessage.error(res.data.message || '添加失败')
  }
}

const openEditSong = (song) => {
  editSongForm.id = song.id
  editSongForm.title = song.title
  editSongForm.duration = song.duration
  editSongForm.genre = song.genre || ''
  showEditSong.value = true
}

const updateSong = async () => {
  if (!editSongForm.title.trim()) {
    ElMessage.warning('请输入歌曲名')
    return
  }
  const res = await songsApi.update(editSongForm.id, {
    title: editSongForm.title,
    duration: editSongForm.duration,
    genre: editSongForm.genre
  })
  if (res.code === 200) {
    ElMessage.success('更新成功')
    showEditSong.value = false
    fetchAlbum()
  } else {
    ElMessage.error(res.message || '更新失败')
  }
}

const deleteSong = async (songId) => {
  const res = await axios.delete(`/api/admin/songs/${songId}`)
  if (res.data.code === 200) {
    ElMessage.success('删除成功')
    fetchAlbum()
  } else {
    ElMessage.error(res.data.message || '删除失败')
  }
}

onMounted(fetchAlbum)
</script>

<style scoped>
.info-card { margin-bottom: 24px; }
.album-header { display: flex; gap: 24px; align-items: center; }
.cover { font-size: 120px; }
.album-info { flex: 1; }
.album-info h1 { margin: 0 0 12px 0; }
.album-info .artist { color: #667eea; cursor: pointer; margin: 0 0 8px 0; }
.album-info .date { color: #909399; margin: 0 0 8px 0; }
.album-info .desc { color: #606266; margin: 0; }
.album-actions { display: flex; gap: 8px; }
.section-header { display: flex; justify-content: space-between; align-items: center; }
</style>
