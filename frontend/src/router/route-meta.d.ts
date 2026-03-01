import 'vue-router'
import type { Role } from '@/types/api'

declare module 'vue-router' {
  interface RouteMeta {
    requiresAuth?: boolean
    hideTopBar?: boolean
    roles?: Role[]
  }
}
