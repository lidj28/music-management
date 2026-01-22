import { createRouter, createWebHistory } from 'vue-router'
import NProgress from 'nprogress'

const routes = [
  { path: '/', name: 'home', component: () => import('../views/Home.vue') },
  { path: '/artists', name: 'artists', component: () => import('../views/Artists.vue') },
  { path: '/artists/:id', name: 'artist-detail', component: () => import('../views/ArtistDetail.vue') },
  { path: '/albums', name: 'albums', component: () => import('../views/Albums.vue') },
  { path: '/albums/:id', name: 'album-detail', component: () => import('../views/AlbumDetail.vue') },
  { path: '/songs', name: 'songs', component: () => import('../views/Songs.vue') },
  { path: '/songs/:id', name: 'song-detail', component: () => import('../views/SongDetail.vue') },
  { path: '/playlists', name: 'playlists', component: () => import('../views/Playlists.vue') },
  { path: '/playlists/:id', name: 'playlist-detail', component: () => import('../views/PlaylistDetail.vue') },
  { path: '/profile', name: 'profile', component: () => import('../views/Profile.vue') },
  { path: '/admin', name: 'admin', component: () => import('../views/Admin.vue') },
  { path: '/login', name: 'login', component: () => import('../views/Login.vue') }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  NProgress.start()

  // 检查登录状态 - 直接从 localStorage 读取，避免 pinia 初始化问题
  const token = localStorage.getItem('token')
  const publicRoutes = ['/', '/artists', '/albums', '/songs', '/admin', '/login']
  const isPublicRoute = publicRoutes.some(route => to.path === route || to.path.startsWith(route + '/'))

  if (isPublicRoute || token) {
    next()
  } else {
    next('/login')
  }
})

router.afterEach(() => {
  NProgress.done()
})

export default router
