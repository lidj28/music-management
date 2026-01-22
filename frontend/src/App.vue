<template>
  <div id="app">
    <el-container class="layout-container">
      <el-header class="header">
        <div class="header-content">
          <div class="logo" @click="$router.push('/')">
            <span class="logo-icon">🎵</span>
            <span class="logo-text">Music Admin</span>
          </div>
          
          <el-menu 
            mode="horizontal" 
            :ellipsis="false" 
            router
            class="nav-menu"
            :default-active="$route.path"
          >
            <el-menu-item index="/">
              <el-icon><HomeFilled /></el-icon>首页
            </el-menu-item>
            <el-menu-item index="/artists">
              <el-icon><Mic /></el-icon>歌手
            </el-menu-item>
            <el-menu-item index="/albums">
              <el-icon><Headset /></el-icon>专辑
            </el-menu-item>
            <el-menu-item index="/songs">
              <el-icon><Headset /></el-icon>歌曲
            </el-menu-item>
            <el-menu-item index="/playlists">
              <el-icon><Collection /></el-icon>歌单
            </el-menu-item>
            <el-menu-item index="/admin">
              <el-icon><Setting /></el-icon>后台
            </el-menu-item>
          </el-menu>

          <div class="user-area">
            <template v-if="userStore.isLoggedIn">
              <div class="user-profile" @click="$router.push('/profile')" style="cursor: pointer;">
                <el-avatar :size="32" class="user-avatar">{{ userStore.user?.username.charAt(0).toUpperCase() }}</el-avatar>
                <span class="username">{{ userStore.user?.username }}</span>
              </div>
              <el-button type="danger" plain size="small" circle @click="userStore.logout()">
                <el-icon><SwitchButton /></el-icon>
              </el-button>
            </template>
            <el-button v-else type="primary" round @click="$router.push('/login')">
              登录 / 注册
            </el-button>
          </div>
        </div>
      </el-header>

      <el-main class="main">
        <router-view v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </el-main>


    </el-container>
  </div>
</template>

<script setup>
import { useUserStore } from './store/user'
import { HomeFilled, Mic, Headset, Collection, Setting, SwitchButton } from '@element-plus/icons-vue'

const userStore = useUserStore()
</script>

<style>
/* Layout */
.layout-container {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

/* Header */
.header {
  height: 64px !important;
  padding: 0 !important;
  position: sticky;
  top: 0;
  z-index: 100;
  background: rgba(255, 255, 255, 0.85);
  backdrop-filter: blur(12px);
  border-bottom: 1px solid rgba(0, 0, 0, 0.05);
  box-shadow: var(--shadow-sm);
}

.header-content {
  max-width: 1200px;
  margin: 0 auto;
  height: 100%;
  display: flex;
  align-items: center;
  padding: 0 24px;
}

.logo {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 20px;
  font-weight: 700;
  color: var(--primary-dark);
  cursor: pointer;
  margin-right: 48px;
  transition: transform 0.2s;
}

.logo:hover {
  transform: scale(1.02);
}

.logo-icon {
  font-size: 24px;
}

/* Navigation */
.nav-menu {
  flex: 1;
  background: transparent !important;
  border: none !important;
  height: 64px;
}

.el-menu-item {
  font-weight: 500;
  color: var(--text-secondary) !important;
  transition: all 0.2s !important;
}

.el-menu-item:hover {
  color: var(--primary-color) !important;
  background: rgba(99, 102, 241, 0.05) !important;
}

.el-menu-item.is-active {
  color: var(--primary-color) !important;
  border-bottom: 2px solid var(--primary-color) !important;
  background: transparent !important;
}

.el-icon {
  margin-right: 6px;
  vertical-align: -2px;
}

/* User Area */
.user-area {
  margin-left: 24px;
  display: flex;
  align-items: center;
  gap: 16px;
}

.user-profile {
  display: flex;
  align-items: center;
  gap: 8px;
}

.user-avatar {
  background: linear-gradient(135deg, var(--primary-color), var(--secondary-color));
  color: white;
  font-weight: 600;
}

.username {
  font-weight: 500;
  color: var(--text-main);
}

/* Main Content */
.main {
  flex: 1;
  width: 100%;
  max-width: 1200px;
  margin: 0 auto;
  padding: 32px 24px;
}


</style>
