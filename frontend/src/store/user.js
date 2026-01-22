import { defineStore } from 'pinia'
import { usersApi } from '../api'

export const useUserStore = defineStore('user', {
  state: () => ({
    token: localStorage.getItem('token') || null,
    user: JSON.parse(localStorage.getItem('user') || 'null')
  }),

  getters: {
    isLoggedIn: (state) => !!state.token
  },

  actions: {
    async login(username, password) {
      try {
        const res = await usersApi.login({ username, password })
        if (res.code === 200) {
          this.token = res.data.token
          this.user = res.data.user
          localStorage.setItem('token', res.data.token)
          localStorage.setItem('user', JSON.stringify(res.data.user))
          return { success: true }
        }
        return { success: false, message: res.message }
      } catch (error) {
        return { success: false, message: '登录失败' }
      }
    },

    async register(username, password, email) {
      try {
        const res = await usersApi.register({ username, password, email })
        if (res.code === 201) {
          return { success: true }
        }
        return { success: false, message: res.message }
      } catch (error) {
        return { success: false, message: '注册失败' }
      }
    },

    logout() {
      this.token = null
      this.user = null
      localStorage.removeItem('token')
      localStorage.removeItem('user')
    },

    async fetchProfile() {
      if (!this.token) return
      try {
        const res = await usersApi.getProfile()
        if (res.code === 200) {
          this.user = res.data
          localStorage.setItem('user', JSON.stringify(res.data))
        }
      } catch (error) {
        this.logout()
      }
    }
  }
})
