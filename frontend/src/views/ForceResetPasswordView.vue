<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { parseApiError } from '@/utils/format'

const authStore = useAuthStore()
const router = useRouter()

const form = reactive({
  oldPassword: '',
  newPassword: '',
  confirmPassword: '',
})

const loading = ref(false)
const errorMessage = ref('')

async function submit() {
  errorMessage.value = ''

  if (form.newPassword.length < 8) {
    errorMessage.value = '新密码至少 8 位'
    return
  }
  if (form.newPassword !== form.confirmPassword) {
    errorMessage.value = '两次输入的新密码不一致'
    return
  }

  loading.value = true
  try {
    await authStore.changePassword(form.oldPassword, form.newPassword)
    authStore.markForceReset(false)
    await router.replace({ name: 'board' })
  } catch (error) {
    errorMessage.value = parseApiError(error)
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <section class="mx-auto mt-8 w-full max-w-xl rounded-3xl border border-slate-200 bg-white p-7 shadow-float sm:mt-20">
    <h1 class="text-2xl font-bold text-slate-900">首次登录需修改密码</h1>
    <p class="mt-1 text-sm text-slate-500">修改成功前，系统将限制访问其它页面。</p>

    <div class="mt-6 grid gap-4">
      <label class="text-sm text-slate-600">
        原密码
        <input
          v-model="form.oldPassword"
          type="password"
          class="mt-1 w-full rounded-xl border-slate-200"
          autocomplete="current-password"
        />
      </label>

      <label class="text-sm text-slate-600">
        新密码
        <input
          v-model="form.newPassword"
          type="password"
          class="mt-1 w-full rounded-xl border-slate-200"
          autocomplete="new-password"
        />
      </label>

      <label class="text-sm text-slate-600">
        确认新密码
        <input
          v-model="form.confirmPassword"
          type="password"
          class="mt-1 w-full rounded-xl border-slate-200"
          autocomplete="new-password"
          @keydown.enter="submit"
        />
      </label>
    </div>

    <p v-if="errorMessage" class="mt-4 text-sm text-rose-500">{{ errorMessage }}</p>

    <button
      type="button"
      class="mt-6 rounded-xl bg-accent-500 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-accent-600 disabled:cursor-not-allowed disabled:opacity-60"
      :disabled="loading"
      @click="submit"
    >
      {{ loading ? '提交中...' : '确认修改并进入系统' }}
    </button>
  </section>
</template>
