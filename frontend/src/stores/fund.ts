import { defineStore } from 'pinia'
import { fundsApi } from '@/api/services'
import type { BoardRecord, ExpenseRecord, ExpenseStatus } from '@/types/api'

interface FundState {
  totalBalance: number
  records: BoardRecord[]
  page: number
  size: number
  totalPages: number
  loading: boolean
  loadingMore: boolean
}

export const useFundStore = defineStore('fund', {
  state: (): FundState => ({
    totalBalance: 0,
    records: [],
    page: 1,
    size: 12,
    totalPages: 1,
    loading: false,
    loadingMore: false,
  }),
  getters: {
    hasMore: (state) => state.page < state.totalPages,
    expenses: (state) => state.records.filter((item): item is ExpenseRecord => item.type === 'expense'),
  },
  actions: {
    async fetchBoard(reset = true) {
      if (this.loading || this.loadingMore) {
        return
      }

      if (reset) {
        this.loading = true
      } else {
        this.loadingMore = true
      }

      try {
        const targetPage = reset ? 1 : this.page + 1
        const payload = await fundsApi.board(targetPage, this.size)
        this.totalBalance = Number(payload.total_balance || 0)
        this.totalPages = Number(payload.total_pages || 1)
        this.page = targetPage

        if (reset) {
          this.records = payload.list
        } else {
          this.records = this.records.concat(payload.list)
        }
      } finally {
        this.loading = false
        this.loadingMore = false
      }
    },
    async refreshBalance() {
      const payload = await fundsApi.board(1, 1)
      this.totalBalance = Number(payload.total_balance || 0)
    },
    updateExpenseInList(expense: ExpenseRecord) {
      const index = this.records.findIndex((item) => item.type === 'expense' && item.id === expense.id)
      if (expense.status === 2) {
        if (index >= 0) {
          this.records.splice(index, 1)
        }
        return
      }
      if (index >= 0) {
        this.records[index] = expense
      }
    },
    removeRecord(type: 'collect' | 'income' | 'expense', id: number) {
      this.records = this.records.filter((item) => !(item.type === type && item.id === id))
    },
    async patchExpenseStatus(id: number, status: ExpenseStatus) {
      const expense = await fundsApi.updateExpenseStatus(id, status)
      this.updateExpenseInList(expense)
      await this.refreshBalance()
      return expense
    },
  },
})
