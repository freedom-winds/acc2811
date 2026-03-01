import { defineStore } from 'pinia'
import type { UploadQueueItem } from '@/types/api'

interface UploadQueueState {
  queues: Record<string, UploadQueueItem[]>
}

function uid() {
  return `${Date.now()}_${Math.random().toString(16).slice(2, 8)}`
}

export const useUploadQueueStore = defineStore('uploadQueue', {
  state: (): UploadQueueState => ({
    queues: {},
  }),
  getters: {
    queue: (state) => (scope: string) => state.queues[scope] || [],
    files: (state) => (scope: string) => (state.queues[scope] || []).map((item) => item.file),
  },
  actions: {
    init(scope: string) {
      if (!this.queues[scope]) {
        this.queues[scope] = []
      }
    },
    ensure(scope: string) {
      this.init(scope)
      return this.queues[scope] || []
    },
    add(scope: string, incoming: File[]) {
      const queue = this.ensure(scope)
      for (const file of incoming) {
        queue.push({
          id: uid(),
          file,
          previewUrl: URL.createObjectURL(file),
          status: 'idle',
        })
      }
    },
    remove(scope: string, id: string) {
      const queue = this.ensure(scope)
      const index = queue.findIndex((item) => item.id === id)
      if (index >= 0) {
        const target = queue[index]
        if (!target) {
          return
        }
        URL.revokeObjectURL(target.previewUrl)
        queue.splice(index, 1)
      }
    },
    clear(scope: string) {
      const queue = this.queues[scope]
      if (!queue) {
        return
      }
      for (const item of queue) {
        URL.revokeObjectURL(item.previewUrl)
      }
      this.queues[scope] = []
    },
  },
})
