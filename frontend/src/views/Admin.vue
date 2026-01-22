<template>
  <div class="admin-page">
    <h1>🎛️ 管理后台</h1>

    <el-card class="stats-card">
      <template #header><span>📊 系统统计</span></template>
      <el-row :gutter="20">
        <el-col :span="6">
          <div class="stat-item">
            <div class="stat-value">{{ stats.artists }}</div>
            <div class="stat-label">歌手</div>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="stat-item">
            <div class="stat-value">{{ stats.albums }}</div>
            <div class="stat-label">专辑</div>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="stat-item">
            <div class="stat-value">{{ stats.songs }}</div>
            <div class="stat-label">歌曲</div>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="stat-item">
            <div class="stat-value">{{ stats.users }}</div>
            <div class="stat-label">用户</div>
          </div>
        </el-col>
      </el-row>
    </el-card>

    <el-tabs v-model="activeTab">
      <el-tab-pane label="添加歌手" name="artist">
        <el-form :model="artistForm" label-width="80px">
          <el-form-item label="歌手名">
            <el-input v-model="artistForm.name" placeholder="请输入歌手名" />
          </el-form-item>
          <el-form-item label="国家">
            <el-input v-model="artistForm.country" placeholder="如：中国" />
          </el-form-item>
          <el-form-item label="简介">
            <el-input v-model="artistForm.bio" type="textarea" placeholder="歌手简介" />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="addArtist">添加歌手</el-button>
          </el-form-item>
        </el-form>
      </el-tab-pane>

      <el-tab-pane label="添加专辑" name="album">
        <el-form :model="albumForm" label-width="80px">
          <el-form-item label="专辑名">
            <el-input v-model="albumForm.title" placeholder="请输入专辑名" />
          </el-form-item>
          <el-form-item label="歌手">
            <el-select v-model="albumForm.artist_id" placeholder="选择歌手">
              <el-option v-for="a in artists" :key="a.id" :label="a.name" :value="a.id" />
            </el-select>
          </el-form-item>
          <el-form-item label="发行日期">
            <el-date-picker v-model="albumForm.release_date" type="date" placeholder="选择日期" value-format="YYYY-MM-DD" />
          </el-form-item>
          <el-form-item label="描述">
            <el-input v-model="albumForm.description" type="textarea" placeholder="专辑描述" />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="addAlbum">添加专辑</el-button>
          </el-form-item>
        </el-form>
      </el-tab-pane>

      <el-tab-pane label="添加歌曲" name="song">
        <el-form :model="songForm" label-width="80px">
          <el-form-item label="歌曲名">
            <el-input v-model="songForm.title" placeholder="请输入歌曲名" />
          </el-form-item>
          <el-form-item label="歌手">
            <el-select v-model="songForm.artist_id" placeholder="选择歌手" @change="loadAlbums">
              <el-option v-for="a in artists" :key="a.id" :label="a.name" :value="a.id" />
            </el-select>
          </el-form-item>
          <el-form-item label="专辑">
            <el-select v-model="songForm.album_id" placeholder="选择专辑">
              <el-option v-for="al in filteredAlbums" :key="al.id" :label="al.title" :value="al.id" />
            </el-select>
          </el-form-item>
          <el-form-item label="时长(秒)">
            <el-input-number v-model="songForm.duration" :min="0" />
          </el-form-item>
          <el-form-item label="流派">
            <el-input v-model="songForm.genre" placeholder="如：流行、摇滚" />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="addSong">添加歌曲</el-button>
          </el-form-item>
        </el-form>
      </el-tab-pane>

      <el-tab-pane label="用户管理" name="users" v-if="isAdmin">
        <el-table :data="users" stripe>
          <el-table-column prop="id" label="ID" width="60" />
          <el-table-column prop="username" label="用户名" />
          <el-table-column prop="email" label="邮箱" />
          <el-table-column label="角色" width="100">
            <template #default="{ row }">
              <el-tag :type="row.is_admin ? 'danger' : 'info'">
                {{ row.is_admin ? '管理员' : '普通用户' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="created_at" label="注册时间" />
          <el-table-column label="操作" width="200">
            <template #default="{ row }">
              <el-button
                v-if="row.id !== userStore.user?.id"
                :type="row.is_admin ? 'warning' : 'success'"
                size="small"
                @click="toggleAdmin(row)"
              >
                {{ row.is_admin ? '取消管理员' : '设为管理员' }}
              </el-button>
              <el-popconfirm
                v-if="row.id !== userStore.user?.id"
                title="确定删除该用户?"
                @confirm="deleteUser(row.id)"
              >
                <template #reference>
                  <el-button type="danger" size="small">删除</el-button>
                </template>
              </el-popconfirm>
              <span v-if="row.id === userStore.user?.id" class="self-tag">当前用户</span>
            </template>
          </el-table-column>
        </el-table>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed, watch } from 'vue'
import { ElMessage } from 'element-plus'
import axios from 'axios'
import { useUserStore } from '../store/user'

const userStore = useUserStore()
const isAdmin = computed(() => userStore.user?.is_admin === true || userStore.user?.is_admin === 1)

const activeTab = ref('artist')
const stats = reactive({ artists: 0, albums: 0, songs: 0, users: 0 })
const artists = ref([])
const albums = ref([])
const users = ref([])

const artistForm = reactive({ name: '', country: '', bio: '', avatar: '' })
const albumForm = reactive({ title: '', artist_id: null, release_date: '', description: '', cover: '' })
const songForm = reactive({ title: '', artist_id: null, album_id: null, duration: 180, genre: '', play_count: 0 })

const filteredAlbums = computed(() => {
  if (!songForm.artist_id) return albums.value
  return albums.value.filter(a => a.artist_id === songForm.artist_id)
})

const fetchStats = async () => {
  const res = await axios.get('/api/admin/stats')
  if (res.data.code === 200) Object.assign(stats, res.data.data)
}

const fetchArtists = async () => {
  const res = await axios.get('/api/artists')
  if (res.data.code === 200) artists.value = res.data.data || []
}

const fetchAlbums = async () => {
  const res = await axios.get('/api/albums')
  if (res.data.code === 200) albums.value = res.data.data || []
}

const fetchUsers = async () => {
  const res = await axios.get('/api/admin/users')
  if (res.data.code === 200) users.value = res.data.data || []
}

const loadAlbums = () => fetchAlbums()

const addArtist = async () => {
  if (!artistForm.name) return ElMessage.warning('请输入歌手名')
  const res = await axios.post('/api/admin/batch/artists', { artists: [artistForm] })
  if (res.data.code === 201) {
    ElMessage.success('添加成功')
    Object.assign(artistForm, { name: '', country: '', bio: '', avatar: '' })
    fetchStats()
    fetchArtists()
  } else {
    ElMessage.error(res.data.message)
  }
}

const addAlbum = async () => {
  if (!albumForm.title || !albumForm.artist_id) return ElMessage.warning('请填写完整信息')
  const res = await axios.post('/api/admin/batch/albums', { albums: [albumForm] })
  if (res.data.code === 201) {
    ElMessage.success('添加成功')
    Object.assign(albumForm, { title: '', artist_id: null, release_date: '', description: '', cover: '' })
    fetchStats()
    fetchAlbums()
  } else {
    ElMessage.error(res.data.message)
  }
}

const addSong = async () => {
  if (!songForm.title || !songForm.artist_id) return ElMessage.warning('请填写完整信息')
  const res = await axios.post('/api/admin/batch/songs', { songs: [songForm] })
  if (res.data.code === 201) {
    ElMessage.success('添加成功')
    Object.assign(songForm, { title: '', artist_id: null, album_id: null, duration: 180, genre: '', play_count: 0 })
    fetchStats()
  } else {
    ElMessage.error(res.data.message)
  }
}

const deleteUser = async (userId) => {
  const res = await axios.delete(`/api/admin/users/${userId}`)
  if (res.data.code === 200) {
    ElMessage.success('删除成功')
    fetchUsers()
    fetchStats()
  } else {
    ElMessage.error(res.data.message)
  }
}

const toggleAdmin = async (user) => {
  const newStatus = !user.is_admin
  const res = await axios.put(`/api/admin/users/${user.id}/admin`, { is_admin: newStatus })
  if (res.data.code === 200) {
    ElMessage.success(res.data.message)
    fetchUsers()
  } else {
    ElMessage.error(res.data.message)
  }
}

watch(activeTab, (val) => {
  if (val === 'users') fetchUsers()
})

onMounted(() => {
  fetchStats()
  fetchArtists()
  fetchAlbums()
})
</script>

<style scoped>
h1 { margin-bottom: 24px; }
.stats-card { margin-bottom: 24px; }
.stat-item { text-align: center; padding: 20px; }
.stat-value { font-size: 32px; font-weight: bold; color: #667eea; }
.stat-label { font-size: 14px; color: #909399; margin-top: 8px; }
.self-tag { color: #909399; font-size: 12px; }
</style>
