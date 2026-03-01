<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { parseApiError } from '@/utils/format'

const authStore = useAuthStore()
const router = useRouter()
const route = useRoute()

const form = reactive({
  username: '',
  password: '',
})

const loading = ref(false)
const errorMessage = ref('')

async function submit() {
  errorMessage.value = ''
  loading.value = true
  try {
    await authStore.login(form.username.trim(), form.password)
    const redirect = (route.query.redirect as string) || ''
    if (authStore.forceResetPwd) {
      await router.push({ name: 'force-reset' })
    } else if (redirect && redirect.startsWith('/')) {
      await router.push(redirect)
    } else {
      await router.push({ name: 'board' })
    }
  } catch (error) {
    errorMessage.value = parseApiError(error)
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <section class="mx-auto mt-8 w-full max-w-md rounded-3xl border border-white/70 bg-white/85 p-7 shadow-float backdrop-blur sm:mt-20">
    <p class="text-sm uppercase tracking-[0.28em] text-accent-500">Class Fund</p>
    <h1 class="mt-2 text-3xl font-bold text-slate-900">欢迎回来</h1>
    <p class="mt-1 text-sm text-slate-500">登录后查看班费公示与操作入口</p>

    <div class="mt-6 space-y-4">
      <label class="block text-sm text-slate-600">
        用户名
        <input
          v-model="form.username"
          type="text"
          autocomplete="username"
          class="mt-1 w-full rounded-xl border-slate-200"
          placeholder="请输入用户名"
          @keydown.enter="submit"
        />
      </label>

      <label class="block text-sm text-slate-600">
        密码
        <input
          v-model="form.password"
          type="password"
          autocomplete="current-password"
          class="mt-1 w-full rounded-xl border-slate-200"
          placeholder="请输入密码"
          @keydown.enter="submit"
        />
      </label>
    </div>

    <p v-if="errorMessage" class="mt-4 text-sm text-rose-500">{{ errorMessage }}</p>

    <button
      type="button"
      class="mt-6 w-full rounded-xl bg-accent-500 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-accent-600 disabled:cursor-not-allowed disabled:opacity-60"
      :disabled="loading || !form.username || !form.password"
      @click="submit"
    >
      {{ loading ? '登录中...' : '登录' }}
    </button>
  </section>
</template>
