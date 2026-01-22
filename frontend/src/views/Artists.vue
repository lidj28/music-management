<template>
  <div class="artists-page">
    <div class="page-header">
      <h1>🎤 歌手列表</h1>
      <el-button type="primary" @click="showAddDialog = true">添加歌手</el-button>
    </div>
    <el-row :gutter="20">
      <el-col :xs="12" :sm="8" :md="6" :lg="4" v-for="artist in artists" :key="artist.id">
        <el-card class="artist-card" shadow="hover">
          <div class="avatar" @click="$router.push(`/artists/${artist.id}`)">🎤</div>
          <h3 @click="$router.push(`/artists/${artist.id}`)">{{ artist.name }}</h3>
          <p>{{ artist.country || '未知' }}</p>
          <div class="card-actions">
            <el-button size="small" @click="$router.push(`/artists/${artist.id}`)">详情</el-button>
            <el-popconfirm title="确定删除该歌手?" @confirm="deleteArtist(artist.id)">
              <template #reference>
                <el-button type="danger" size="small">删除</el-button>
              </template>
            </el-popconfirm>
          </div>
        </el-card>
      </el-col>
    </el-row>
    <el-empty v-if="!artists.length" description="暂无歌手" />

    <!-- 添加歌手对话框 -->
    <el-dialog v-model="showAddDialog" title="添加歌手" width="450px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="歌手名">
          <el-input v-model="form.name" placeholder="请输入歌手名" />
        </el-form-item>
        <el-form-item label="国家">
          <el-input v-model="form.country" placeholder="如：中国" />
        </el-form-item>
        <el-form-item label="简介">
          <el-input v-model="form.bio" type="textarea" placeholder="歌手简介" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAddDialog = false">取消</el-button>
        <el-button type="primary" @click="addArtist">添加</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import axios from 'axios'
import { artistsApi } from '../api'

const artists = ref([])
const showAddDialog = ref(false)
const form = reactive({ name: '', country: '', bio: '', avatar: '' })

const fetchArtists = async () => {
  const res = await artistsApi.getAll()
  if (res.code === 200) artists.value = res.data || []
}

const addArtist = async () => {
  if (!form.name) return ElMessage.warning('请输入歌手名')
  const res = await axios.post('/api/admin/batch/artists', { artists: [form] })
  if (res.data.code === 201) {
    ElMessage.success('添加成功')
    showAddDialog.value = false
    Object.assign(form, { name: '', country: '', bio: '', avatar: '' })
    fetchArtists()
  } else {
    ElMessage.error(res.data.message)
  }
}

const deleteArtist = async (id) => {
  const res = await axios.delete(`/api/admin/artists/${id}`)
  if (res.data.code === 200) {
    ElMessage.success('删除成功')
    fetchArtists()
  } else {
    ElMessage.error(res.data.message)
  }
}

onMounted(fetchArtists)
</script>

<style scoped>
.page-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px; }
.page-header h1 { margin: 0; }
.artist-card { text-align: center; margin-bottom: 20px; }
.artist-card:hover { transform: translateY(-4px); transition: .3s; }
.avatar { font-size: 64px; margin-bottom: 12px; cursor: pointer; }
h3 { margin: 0 0 8px 0; cursor: pointer; }
p { margin: 0 0 12px 0; color: #909399; }
.card-actions { display: flex; justify-content: center; gap: 8px; }
</style>
