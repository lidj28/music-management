import axios from 'axios'
import { ElMessage } from 'element-plus'

const api = axios.create({
  baseURL: '/api',
  timeout: 10000
})

// 请求拦截器 - 添加token
api.interceptors.request.use(config => {
  const token = localStorage.getItem('token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

// 响应拦截器
api.interceptors.response.use(
  res => res.data,
  err => {
    console.error('API Error:', err)
    const message = err.response?.data?.message || err.message || '请求失败'
    ElMessage.error(message)
    return Promise.resolve({ success: false, code: err.response?.status || 500, message })
  }
)

// 歌手 API
export const artistsApi = {
  getAll: (params) => api.get('/artists', { params }),
  getById: (id) => api.get(`/artists/${id}`),
  create: (data) => api.post('/artists', data),
  update: (id, data) => api.put(`/artists/${id}`, data),
  delete: (id) => api.delete(`/artists/${id}`)
}

// 专辑 API
export const albumsApi = {
  getAll: (params) => api.get('/albums', { params }),
  getById: (id) => api.get(`/albums/${id}`),
  create: (data) => api.post('/albums', data),
  update: (id, data) => api.put(`/albums/${id}`, data),
  delete: (id) => api.delete(`/albums/${id}`)
}

// 歌曲 API
export const songsApi = {
  getAll: (params) => api.get('/songs', { params }),
  getById: (id) => api.get(`/songs/${id}`),
  create: (data) => api.post('/songs', data),
  update: (id, data) => api.put(`/songs/${id}`, data),
  delete: (id) => api.delete(`/songs/${id}`),
  play: (id) => api.post(`/songs/${id}/play`)
}

// 用户 API
export const usersApi = {
  register: (data) => api.post('/users/register', data),
  login: (data) => api.post('/users/login', data),
  getProfile: () => api.get('/users/profile'),
  updateProfile: (data) => api.put('/users/profile', data),
  changePassword: (data) => api.put('/users/password', data)
}

// 播放列表 API
export const playlistsApi = {
  getAll: (params) => api.get('/playlists', { params }),
  getMy: () => api.get('/playlists/my'),
  getById: (id) => api.get(`/playlists/${id}`),
  create: (data) => api.post('/playlists', data),
  addSong: (id, songId) => api.post(`/playlists/${id}/songs`, { song_id: songId }),
  removeSong: (id, songId) => api.delete(`/playlists/${id}/songs/${songId}`),
  delete: (id) => api.delete(`/playlists/${id}`)
}

// 评论 API
export const commentsApi = {
  getBySong: (songId) => api.get(`/songs/${songId}/comments`),
  create: (songId, data) => api.post(`/songs/${songId}/comments`, data),
  delete: (id) => api.delete(`/comments/${id}`)
}

export default api
