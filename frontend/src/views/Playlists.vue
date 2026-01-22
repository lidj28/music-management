<template>
  <div class="playlists-page">
    <div class="page-header">
      <h1>📋 我的播放列表</h1>
      <el-button type="primary" @click="showCreate = true" v-if="userStore.isLoggedIn">创建列表</el-button>
    </div>

    <el-alert v-if="!userStore.isLoggedIn" type="info" :closable="false" show-icon>
      <template #title>
        请先 <router-link to="/login">登录</router-link> 查看和管理播放列表
      </template>
    </el-alert>

    <el-row :gutter="20" v-else>
      <el-col :xs="24" :sm="12" :md="8" :lg="6" v-for="p in playlists" :key="p.id">
        <el-card class="playlist-card" shadow="hover">
          <div class="playlist-icon" @click="$router.push(`/playlists/${p.id}`)">📋</div>
          <h3 @click="$router.push(`/playlists/${p.id}`)">{{ p.name }}</h3>
          <p class="desc">{{ p.description || '暂无描述' }}</p>
          <p class="meta">
            <span>🎵 {{ p.song_count || 0 }}首</span>
            <span>{{ p.is_public ? '🌐 公开' : '🔒 私密' }}</span>
          </p>
          <div class="card-actions">
            <el-button size="small" @click="$router.push(`/playlists/${p.id}`)">查看</el-button>
            <el-popconfirm title="确定删除该播放列表?" @confirm="deletePlaylist(p.id)">
              <template #reference>
                <el-button type="danger" size="small">删除</el-button>
              </template>
            </el-popconfirm>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-empty v-if="userStore.isLoggedIn && !playlists.length" description="暂无播放列表" />

    <!-- 创建对话框 -->
    <el-dialog v-model="showCreate" title="创建播放列表" width="400px">
      <el-form :model="newPlaylist" label-width="80px">
        <el-form-item label="名称">
          <el-input v-model="newPlaylist.name" placeholder="请输入列表名称" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="newPlaylist.description" type="textarea" placeholder="请输入描述" />
        </el-form-item>
        <el-form-item label="公开">
          <el-switch v-model="newPlaylist.is_public" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreate = false">取消</el-button>
        <el-button type="primary" @click="createPlaylist">创建</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { playlistsApi } from '../api'
import { useUserStore } from '../store/user'

const userStore = useUserStore()
const playlists = ref([])
const showCreate = ref(false)
const newPlaylist = reactive({ name: '', description: '', is_public: true })

const fetchPlaylists = async () => {
  if (!userStore.isLoggedIn) return
  const res = await playlistsApi.getMy()
  if (res.code === 200) playlists.value = res.data || []
}

const createPlaylist = async () => {
  if (!newPlaylist.name.trim()) {
    ElMessage.warning('请输入列表名称')
    return
  }
  const res = await playlistsApi.create(newPlaylist)
  if (res.code === 201) {
    ElMessage.success('创建成功')
    showCreate.value = false
    newPlaylist.name = ''
    newPlaylist.description = ''
    newPlaylist.is_public = true
    fetchPlaylists()
  } else {
    ElMessage.error(res.message || '创建失败')
  }
}

const deletePlaylist = async (id) => {
  const res = await playlistsApi.delete(id)
  if (res.code === 200) {
    ElMessage.success('删除成功')
    fetchPlaylists()
  } else {
    ElMessage.error(res.message || '删除失败')
  }
}

onMounted(fetchPlaylists)
</script>

<style scoped>
.page-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px; }
.page-header h1 { margin: 0; }
.playlist-card { cursor: pointer; text-align: center; margin-bottom: 20px; }
.playlist-card:hover { transform: translateY(-4px); transition: .3s; }
.playlist-icon { font-size: 64px; margin-bottom: 12px; }
.playlist-card h3 { margin: 0 0 8px 0; }
.playlist-card .desc { color: #909399; font-size: 14px; margin: 0 0 8px 0; }
.playlist-card .meta { color: #606266; font-size: 12px; margin: 0; }
.playlist-card .meta span { margin: 0 8px; }
.card-actions { display: flex; justify-content: center; gap: 8px; margin-top: 12px; }
</style>
