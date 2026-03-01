import { defineStore } from 'pinia'
import { usersApi } from '@/api/services'
import type { UserListItem } from '@/types/api'

interface UsersState {
  users: UserListItem[]
  loading: boolean
}

export const useUsersStore = defineStore('users', {
  state: (): UsersState => ({
    users: [],
    loading: false,
  }),
  actions: {
    async fetchUsers() {
      this.loading = true
      try {
        this.users = await usersApi.list()
      } finally {
        this.loading = false
      }
    },
    async updateRole(id: number, role: 'admin' | 'user') {
      const updated = await usersApi.updateRole(id, role)
      const index = this.users.findIndex((item) => item.id === id)
      if (index >= 0) {
        this.users[index] = updated
      }
    },
  },
})
