<template>
  <div class="artist-detail" v-if="artist">
    <el-card class="info-card">
      <div class="artist-header">
        <el-avatar :size="120">{{ artist.name.charAt(0) }}</el-avatar>
        <div class="artist-info">
          <h1>{{ artist.name }}</h1>
          <p class="country">{{ artist.country || '未知地区' }}</p>
          <p class="bio">{{ artist.bio || '暂无简介' }}</p>
        </div>
        <div class="artist-actions">
          <el-button type="primary" @click="showEditArtist = true">编辑歌手</el-button>
          <el-popconfirm title="确定删除该歌手？删除后相关专辑和歌曲也会被删除" @confirm="deleteArtist">
            <template #reference>
              <el-button type="danger">删除歌手</el-button>
            </template>
          </el-popconfirm>
        </div>
      </div>
    </el-card>

    <el-card class="section-card">
      <template #header>
        <div class="section-header">
          <span>💿 专辑 ({{ artist.albums?.length || 0 }})</span>
          <el-button type="primary" size="small" @click="showAddAlbum = true">添加专辑</el-button>
        </div>
      </template>
      <el-row :gutter="16">
        <el-col :span="6" v-for="album in artist.albums" :key="album.id">
          <div class="album-item">
            <div class="cover" @click="$router.push(`/albums/${album.id}`)">💿</div>
            <h4 @click="$router.push(`/albums/${album.id}`)">{{ album.title }}</h4>
            <p>{{ album.release_date }}</p>
            <el-popconfirm title="确定删除该专辑?" @confirm="deleteAlbum(album.id)">
              <template #reference>
                <el-button type="danger" size="small">删除</el-button>
              </template>
            </el-popconfirm>
          </div>
        </el-col>
      </el-row>
      <el-empty v-if="!artist.albums?.length" description="暂无专辑" />
    </el-card>

    <el-card class="section-card">
      <template #header>
        <div class="section-header">
          <span>🎵 热门歌曲 ({{ artist.songs?.length || 0 }})</span>
          <el-button type="primary" size="small" @click="showAddSong = true">添加歌曲</el-button>
        </div>
      </template>
      <el-table :data="artist.songs" stripe>
        <el-table-column type="index" width="50" />
        <el-table-column prop="title" label="歌曲名" />
        <el-table-column prop="genre" label="流派" width="100" />
        <el-table-column label="时长" width="80">
          <template #default="{ row }">{{ formatDuration(row.duration) }}</template>
        </el-table-column>
        <el-table-column label="播放次数" width="120">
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
      <el-empty v-if="!artist.songs?.length" description="暂无歌曲" />
    </el-card>

    <!-- 编辑歌手对话框 -->
    <el-dialog v-model="showEditArtist" title="编辑歌手" width="500px">
      <el-form :model="editArtistForm" label-width="80px">
        <el-form-item label="歌手名">
          <el-input v-model="editArtistForm.name" placeholder="请输入歌手名" />
        </el-form-item>
        <el-form-item label="国家">
          <el-input v-model="editArtistForm.country" placeholder="如：中国" />
        </el-form-item>
        <el-form-item label="简介">
          <el-input v-model="editArtistForm.bio" type="textarea" placeholder="歌手简介" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showEditArtist = false">取消</el-button>
        <el-button type="primary" @click="updateArtist">保存</el-button>
      </template>
    </el-dialog>

    <!-- 添加专辑对话框 -->
    <el-dialog v-model="showAddAlbum" title="添加专辑" width="500px">
      <el-form :model="albumForm" label-width="80px">
        <el-form-item label="专辑名">
          <el-input v-model="albumForm.title" placeholder="请输入专辑名" />
        </el-form-item>
        <el-form-item label="发行日期">
          <el-date-picker v-model="albumForm.release_date" type="date" placeholder="选择日期" value-format="YYYY-MM-DD" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="albumForm.description" type="textarea" placeholder="专辑描述" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAddAlbum = false">取消</el-button>
        <el-button type="primary" @click="addAlbum">添加</el-button>
      </template>
    </el-dialog>

    <!-- 添加歌曲对话框 -->
    <el-dialog v-model="showAddSong" title="添加歌曲" width="500px">
      <el-form :model="songForm" label-width="80px">
        <el-form-item label="歌曲名">
          <el-input v-model="songForm.title" placeholder="请输入歌曲名" />
        </el-form-item>
        <el-form-item label="专辑">
          <el-select v-model="songForm.album_id" placeholder="选择专辑" clearable>
            <el-option v-for="al in artist.albums" :key="al.id" :label="al.title" :value="al.id" />
          </el-select>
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
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { artistsApi } from '../api'
import { ElMessage } from 'element-plus'
import axios from 'axios'

const route = useRoute()
const router = useRouter()
const artist = ref(null)

const showEditArtist = ref(false)
const showAddAlbum = ref(false)
const showAddSong = ref(false)

const editArtistForm = reactive({ name: '', country: '', bio: '' })
const albumForm = reactive({ title: '', release_date: '', description: '' })
const songForm = reactive({ title: '', album_id: null, duration: 180, genre: '' })

const formatDuration = (seconds) => {
  const min = Math.floor(seconds / 60)
  const sec = seconds % 60
  return `${min}:${sec.toString().padStart(2, '0')}`
}

const formatCount = (count) => {
  if (count >= 10000) return (count / 10000).toFixed(1) + '万'
  return count
}

const fetchArtist = async () => {
  const res = await artistsApi.getById(route.params.id)
  if (res.code === 200) {
    artist.value = res.data
    // 同步编辑表单
    editArtistForm.name = res.data.name
    editArtistForm.country = res.data.country || ''
    editArtistForm.bio = res.data.bio || ''
  }
}

const updateArtist = async () => {
  if (!editArtistForm.name.trim()) {
    ElMessage.warning('请输入歌手名')
    return
  }
  const res = await artistsApi.update(route.params.id, editArtistForm)
  if (res.code === 200) {
    ElMessage.success('更新成功')
    showEditArtist.value = false
    fetchArtist()
  } else {
    ElMessage.error(res.message || '更新失败')
  }
}

const deleteArtist = async () => {
  const res = await axios.delete(`/api/admin/artists/${route.params.id}`)
  if (res.data.code === 200) {
    ElMessage.success('删除成功')
    router.push('/artists')
  } else {
    ElMessage.error(res.data.message || '删除失败')
  }
}

const addAlbum = async () => {
  if (!albumForm.title.trim()) {
    ElMessage.warning('请输入专辑名')
    return
  }
  const res = await axios.post('/api/admin/batch/albums', {
    albums: [{
      title: albumForm.title,
      artist_id: parseInt(route.params.id),
      release_date: albumForm.release_date,
      description: albumForm.description
    }]
  })
  if (res.data.code === 201) {
    ElMessage.success('添加成功')
    showAddAlbum.value = false
    albumForm.title = ''
    albumForm.release_date = ''
    albumForm.description = ''
    fetchArtist()
  } else {
    ElMessage.error(res.data.message || '添加失败')
  }
}

const deleteAlbum = async (albumId) => {
  const res = await axios.delete(`/api/admin/albums/${albumId}`)
  if (res.data.code === 200) {
    ElMessage.success('删除成功')
    fetchArtist()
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
      artist_id: parseInt(route.params.id),
      album_id: songForm.album_id,
      duration: songForm.duration,
      genre: songForm.genre
    }]
  })
  if (res.data.code === 201) {
    ElMessage.success('添加成功')
    showAddSong.value = false
    songForm.title = ''
    songForm.album_id = null
    songForm.duration = 180
    songForm.genre = ''
    fetchArtist()
  } else {
    ElMessage.error(res.data.message || '添加失败')
  }
}

const deleteSong = async (songId) => {
  const res = await axios.delete(`/api/admin/songs/${songId}`)
  if (res.data.code === 200) {
    ElMessage.success('删除成功')
    fetchArtist()
  } else {
    ElMessage.error(res.data.message || '删除失败')
  }
}

onMounted(fetchArtist)
</script>

<style scoped>
.info-card { margin-bottom: 24px; }
.artist-header { display: flex; gap: 24px; align-items: center; }
.artist-info { flex: 1; }
.artist-info h1 { margin: 0 0 8px 0; }
.artist-info .country { color: #667eea; margin: 0 0 12px 0; }
.artist-info .bio { color: #606266; margin: 0; }
.artist-actions { display: flex; gap: 8px; }
.section-card { margin-bottom: 24px; }
.section-header { display: flex; justify-content: space-between; align-items: center; }
.album-item { text-align: center; padding: 16px; cursor: pointer; border-radius: 8px; transition: all 0.3s; }
.album-item:hover { background: #f5f7fa; }
.album-item .cover { font-size: 48px; }
.album-item h4 { margin: 8px 0 4px 0; }
.album-item p { color: #909399; margin: 0 0 8px 0; font-size: 12px; }
</style>
