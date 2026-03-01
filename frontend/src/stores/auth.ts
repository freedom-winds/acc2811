import { defineStore } from 'pinia'
import { authApi } from '@/api/services'
import type { UserPublic } from '@/types/api'

interface AuthState {
  token: string
  user: UserPublic | null
  bootstrapped: boolean
}

const TOKEN_KEY = 'fund_token'

export const useAuthStore = defineStore('auth', {
  state: (): AuthState => ({
    token: localStorage.getItem(TOKEN_KEY) || '',
    user: null,
    bootstrapped: false,
  }),
  getters: {
    isAuthenticated: (state) => Boolean(state.token && state.user),
    role: (state) => state.user?.role,
    forceResetPwd: (state) => Boolean(state.user?.force_reset_pwd),
  },
  actions: {
    persistToken(token: string) {
      this.token = token
      if (token) {
        localStorage.setItem(TOKEN_KEY, token)
      } else {
        localStorage.removeItem(TOKEN_KEY)
      }
    },
    clearSession() {
      this.persistToken('')
      this.user = null
    },
    async bootstrap() {
      if (this.bootstrapped) {
        return
      }
      this.bootstrapped = true

      if (!this.token) {
        return
      }

      try {
        this.user = await authApi.me()
      } catch {
        this.clearSession()
      }
    },
    async login(username: string, password: string) {
      const payload = await authApi.login(username, password)
      this.persistToken(payload.token)
      this.user = payload.user
    },
    async fetchMe() {
      this.user = await authApi.me()
      return this.user
    },
    async changePassword(oldPassword: string, newPassword: string) {
      this.user = await authApi.changePassword(oldPassword, newPassword)
      return this.user
    },
    async logout() {
      try {
        await authApi.logout()
      } finally {
        this.clearSession()
      }
    },
    markForceReset(enabled: boolean) {
      if (!this.user) {
        return
      }
      this.user = {
        ...this.user,
        force_reset_pwd: enabled,
        pwd_changed: enabled ? 0 : 1,
      }
    },
  },
})
