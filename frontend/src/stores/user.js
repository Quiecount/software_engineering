import { defineStore } from 'pinia'

import { getUser, setUser as persistUser, clearAuth } from '../utils/storage'

export const useUserStore = defineStore('user', {
  state: () => ({
    user: getUser(),
    token: localStorage.getItem('dorm_token') || ''
  }),
  getters: {
    isLogin: (state) => !!state.token,
    role: (state) => (state.user ? state.user.role : ''),
    homePath() {
      if (this.role === 'admin') return '/admin'
      if (this.role === 'worker') return '/worker'
      return '/student'
    }
  },
  actions: {
    setAuth(token, user) {
      this.token = token
      this.user = user
      localStorage.setItem('dorm_token', token)
      persistUser(user)
    },
    updateUser(user) {
      this.user = user
      persistUser(user)
    },
    logout() {
      this.token = ''
      this.user = null
      clearAuth()
    }
  }
})
