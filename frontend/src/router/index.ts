import { createRouter, createWebHistory } from 'vue-router'
import type { Pinia } from 'pinia'
import type { Role } from '@/types/api'
import { useAuthStore } from '@/stores/auth'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      redirect: '/board',
    },
    {
      path: '/login',
      name: 'login',
      component: () => import('@/views/LoginView.vue'),
      meta: {
        hideTopBar: true,
      },
    },
    {
      path: '/force-reset-password',
      name: 'force-reset',
      component: () => import('@/views/ForceResetPasswordView.vue'),
      meta: {
        requiresAuth: true,
        hideTopBar: true,
      },
    },
    {
      path: '/board',
      name: 'board',
      component: () => import('@/views/BoardView.vue'),
      meta: {
        requiresAuth: true,
      },
    },
    {
      path: '/expense-submit',
      name: 'expense-submit',
      component: () => import('@/views/ExpenseSubmitView.vue'),
      meta: {
        requiresAuth: true,
        roles: ['admin', 'super'] as Role[],
      },
    },
    {
      path: '/super',
      name: 'super-console',
      component: () => import('@/views/SuperConsoleView.vue'),
      meta: {
        requiresAuth: true,
        roles: ['super'] as Role[],
      },
    },
    {
      path: '/super/records',
      name: 'super-records',
      component: () => import('@/views/SuperRecordsView.vue'),
      meta: {
        requiresAuth: true,
        roles: ['super'] as Role[],
      },
    },
  ],
})

export function setupRouterGuards(pinia: Pinia) {
  const auth = useAuthStore(pinia)

  router.beforeEach(async (to) => {
    await auth.bootstrap()

    if (to.name === 'login' && auth.isAuthenticated) {
      return auth.forceResetPwd ? { name: 'force-reset' } : { name: 'board' }
    }

    if (to.meta.requiresAuth && !auth.isAuthenticated) {
      return { name: 'login', query: { redirect: to.fullPath } }
    }

    if (auth.isAuthenticated && auth.forceResetPwd && to.name !== 'force-reset') {
      return { name: 'force-reset' }
    }

    if (auth.isAuthenticated && !auth.forceResetPwd && to.name === 'force-reset') {
      return { name: 'board' }
    }

    const roles = to.meta.roles
    if (roles?.length && auth.user && !roles.includes(auth.user.role)) {
      return { name: 'board' }
    }

    return true
  })
}

export default router
