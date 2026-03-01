import { createApp } from 'vue'
import { createPinia } from 'pinia'
import App from '@/App.vue'
import router, { setupRouterGuards } from '@/router'
import { setAuthEventHandlers } from '@/api/http'
import { useAuthStore } from '@/stores/auth'
import '@/style.css'

const app = createApp(App)
const pinia = createPinia()

app.use(pinia)
setupRouterGuards(pinia)

setAuthEventHandlers({
  onForceReset: () => {
    const auth = useAuthStore(pinia)
    auth.markForceReset(true)
    if (router.currentRoute.value.name !== 'force-reset') {
      router.push({ name: 'force-reset' })
    }
  },
  onUnauthorized: () => {
    const auth = useAuthStore(pinia)
    auth.clearSession()
    if (router.currentRoute.value.meta.requiresAuth) {
      router.push({ name: 'login' })
    }
  },
})

app.use(router)
app.mount('#app')
