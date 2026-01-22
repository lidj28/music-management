<template>
  <div class="songs-page">
    <div class="page-header">
      <h1>🎵 歌曲列表</h1>
      <el-button type="primary" @click="showAddDialog = true">添加歌曲</el-button>
    </div>
    <el-table :data="songs" stripe>
      <el-table-column type="index" width="50" />
      <el-table-column prop="title" label="歌曲名" />
      <el-table-column prop="artist_name" label="歌手" />
      <el-table-column prop="album_title" label="专辑" />
      <el-table-column prop="genre" label="流派" width="100" />
      <el-table-column label="时长" width="80">
        <template #default="{ row }">{{ formatDuration(row.duration) }}</template>
      </el-table-column>
      <el-table-column label="播放" width="100">
        <template #default="{ row }">{{ formatCount(row.play_count) }}</template>
      </el-table-column>
      <el-table-column label="操作" width="150">
        <template #default="{ row }">
          <el-button size="small" @click="$router.push(`/songs/${row.id}`)">详情</el-button>
          <el-popconfirm title="确定删除该歌曲?" @confirm="deleteSong(row.id)">
            <template #reference>
              <el-button type="danger" size="small">删除</el-button>
            </template>
          </el-popconfirm>
        </template>
      </el-table-column>
    </el-table>
    <el-empty v-if="!songs.length" description="暂无歌曲" />

    <!-- 添加歌曲对话框 -->
    <el-dialog v-model="showAddDialog" title="添加歌曲" width="500px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="歌曲名">
          <el-input v-model="form.title" placeholder="请输入歌曲名" />
        </el-form-item>
        <el-form-item label="歌手">
          <el-select v-model="form.artist_id" placeholder="选择歌手" @change="loadAlbums">
            <el-option v-for="a in artists" :key="a.id" :label="a.name" :value="a.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="专辑">
          <el-select v-model="form.album_id" placeholder="选择专辑" clearable>
            <el-option v-for="al in filteredAlbums" :key="al.id" :label="al.title" :value="al.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="时长(秒)">
          <el-input-number v-model="form.duration" :min="0" />
        </el-form-item>
        <el-form-item label="流派">
          <el-input v-model="form.genre" placeholder="如：流行、摇滚" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAddDialog = false">取消</el-button>
        <el-button type="primary" @click="addSong">添加</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import axios from 'axios'
import { songsApi, artistsApi, albumsApi } from '../api'

const songs = ref([])
const artists = ref([])
const albums = ref([])
const showAddDialog = ref(false)
const form = reactive({ title: '', artist_id: null, album_id: null, duration: 180, genre: '', play_count: 0 })

const formatDuration = (s) => s ? `${Math.floor(s/60)}:${(s%60).toString().padStart(2,'0')}` : '0:00'
const formatCount = (c) => c >= 10000 ? (c/10000).toFixed(1)+'万' : (c || 0)

const filteredAlbums = computed(() => {
  if (!form.artist_id) return albums.value
  return albums.value.filter(a => a.artist_id === form.artist_id)
})

const fetchSongs = async () => {
  const res = await songsApi.getAll({ per_page: 50 })
  if (res.code === 200) songs.value = res.data || []
}

const fetchArtists = async () => {
  const res = await artistsApi.getAll()
  if (res.code === 200) artists.value = res.data || []
}

const fetchAlbums = async () => {
  const res = await albumsApi.getAll()
  if (res.code === 200) albums.value = res.data || []
}

const loadAlbums = () => fetchAlbums()

const addSong = async () => {
  if (!form.title || !form.artist_id) return ElMessage.warning('请填写完整信息')
  const res = await axios.post('/api/admin/batch/songs', { songs: [form] })
  if (res.data.code === 201) {
    ElMessage.success('添加成功')
    showAddDialog.value = false
    Object.assign(form, { title: '', artist_id: null, album_id: null, duration: 180, genre: '', play_count: 0 })
    fetchSongs()
  } else {
    ElMessage.error(res.data.message)
  }
}

const deleteSong = async (id) => {
  const res = await axios.delete(`/api/admin/songs/${id}`)
  if (res.data.code === 200) {
    ElMessage.success('删除成功')
    fetchSongs()
  } else {
    ElMessage.error(res.data.message)
  }
}

onMounted(() => {
  fetchSongs()
  fetchArtists()
  fetchAlbums()
})
</script>

<style scoped>
.page-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px; }
.page-header h1 { margin: 0; }
</style>
