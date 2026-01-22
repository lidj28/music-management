<template>
  <div class="albums-page">
    <div class="page-header">
      <h2>💿 专辑列表</h2>
      <el-button type="primary" @click="showAddDialog = true">
        <el-icon><Plus /></el-icon> 添加专辑
      </el-button>
    </div>

    <el-row :gutter="20">
      <el-col :span="6" v-for="album in albums" :key="album.id">
        <el-card class="album-card" @click="$router.push(`/albums/${album.id}`)">
          <div class="album-cover">💿</div>
          <h3>{{ album.title }}</h3>
          <p class="artist">{{ album.artist_name }}</p>
          <p class="date">{{ album.release_date }}</p>
          <div class="card-actions" @click.stop>
            <el-button size="small" type="danger" @click="deleteAlbum(album.id)">删除</el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-pagination
      v-if="total > 0"
      :current-page="page"
      :page-size="perPage"
      :total="total"
      @current-change="handlePageChange"
      layout="prev, pager, next"
      class="pagination"
    />

    <!-- 添加对话框 -->
    <el-dialog v-model="showAddDialog" title="添加专辑" width="500px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="专辑名">
          <el-input v-model="form.title" placeholder="请输入专辑名" />
        </el-form-item>
        <el-form-item label="歌手">
          <el-select v-model="form.artist_id" placeholder="请选择歌手" style="width: 100%">
            <el-option v-for="a in artistOptions" :key="a.id" :label="a.name" :value="a.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="发行日期">
          <el-date-picker v-model="form.release_date" type="date" value-format="YYYY-MM-DD" style="width: 100%" />
        </el-form-item>
        <el-form-item label="简介">
          <el-input v-model="form.description" type="textarea" :rows="3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAddDialog = false">取消</el-button>
        <el-button type="primary" @click="saveAlbum">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { albumsApi, artistsApi } from '../api'

const albums = ref([])
const artistOptions = ref([])
const page = ref(1)
const perPage = ref(12)
const total = ref(0)
const showAddDialog = ref(false)
const form = ref({ title: '', artist_id: null, release_date: '', description: '' })

const loadAlbums = async () => {
  const res = await albumsApi.getAll({ page: page.value, per_page: perPage.value })
  albums.value = res.data || []
  total.value = res.total || 0
}

const loadArtists = async () => {
  const res = await artistsApi.getAll({ per_page: 100 })
  artistOptions.value = res.data || []
}

const handlePageChange = (p) => { page.value = p; loadAlbums() }

const saveAlbum = async () => {
  if (!form.value.title || !form.value.artist_id) {
    ElMessage.warning('请填写必填项')
    return
  }
  await albumsApi.create(form.value)
  ElMessage.success('添加成功')
  showAddDialog.value = false
  form.value = { title: '', artist_id: null, release_date: '', description: '' }
  loadAlbums()
}

const deleteAlbum = async (id) => {
  await ElMessageBox.confirm('确定删除该专辑？', '提示', { type: 'warning' })
  await albumsApi.delete(id)
  ElMessage.success('删除成功')
  loadAlbums()
}

onMounted(() => { loadAlbums(); loadArtists() })
</script>

<style scoped>
.page-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px; }
.album-card { text-align: center; cursor: pointer; margin-bottom: 20px; transition: all 0.3s; }
.album-card:hover { transform: translateY(-4px); box-shadow: 0 4px 12px rgba(0,0,0,0.15); }
.album-cover { font-size: 64px; margin-bottom: 12px; }
.album-card h3 { margin: 0 0 8px 0; }
.album-card .artist { color: #667eea; margin: 0 0 4px 0; }
.album-card .date { color: #909399; margin: 0 0 12px 0; font-size: 12px; }
.card-actions { display: flex; justify-content: center; }
.pagination { margin-top: 24px; justify-content: center; }
</style>
