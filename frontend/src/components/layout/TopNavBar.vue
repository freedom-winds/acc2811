<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { LayoutList, ReceiptText, ShieldCheck, TableProperties, LogOut } from 'lucide-vue-next'
import { useAuthStore } from '@/stores/auth'
import { useFundStore } from '@/stores/fund'
import { currency } from '@/utils/format'

const authStore = useAuthStore()
const fundStore = useFundStore()
const router = useRouter()
const route = useRoute()

const links = computed(() => {
  const all = [
    { name: 'board', label: '公示板', icon: LayoutList, show: true },
    {
      name: 'expense-submit',
      label: '提交报销',
      icon: ReceiptText,
      show: authStore.role === 'admin' || authStore.role === 'super',
    },
    {
      name: 'super-console',
      label: '管理台',
      icon: ShieldCheck,
      show: authStore.role === 'super',
    },
    {
      name: 'super-records',
      label: '总表',
      icon: TableProperties,
      show: authStore.role === 'super',
    },
  ]

  return all.filter((item) => item.show)
})

async function logout() {
  await authStore.logout()
  await router.push({ name: 'login' })
}

onMounted(() => {
  if (authStore.isAuthenticated) {
    fundStore.refreshBalance().catch(() => undefined)
  }
})
</script>

<template>
  <header class="sticky top-0 z-30 border-b border-slate-200/70 bg-white/80 backdrop-blur-md">
    <div class="mx-auto flex h-16 w-full max-w-6xl items-center justify-between px-4 sm:px-6">
      <div class="flex items-center gap-4">
        <div class="rounded-xl bg-gradient-to-br from-accent-500 to-accent-600 px-3 py-1.5 text-sm font-bold text-white shadow-float">
          班费透明账本
        </div>
        <nav class="hidden items-center gap-1 md:flex">
          <button
            v-for="link in links"
            :key="link.name"
            type="button"
            class="flex items-center gap-1.5 rounded-lg px-3 py-2 text-sm transition"
            :class="route.name === link.name ? 'bg-accent-50 text-accent-600' : 'text-slate-600 hover:bg-slate-100'"
            @click="router.push({ name: link.name })"
          >
            <component :is="link.icon" class="h-4 w-4" />
            <span>{{ link.label }}</span>
          </button>
        </nav>
      </div>

      <div class="flex items-center gap-3">
        <div class="hidden rounded-xl border border-slate-200 bg-white px-3 py-1.5 text-sm text-slate-700 shadow-sm sm:block">
          当前余额
          <span class="ml-1 font-semibold text-accent-600">{{ currency(fundStore.totalBalance) }}</span>
        </div>

        <div class="rounded-xl bg-slate-100 px-3 py-1.5 text-sm text-slate-700">
          {{ authStore.user?.username }} · {{ authStore.user?.role }}
        </div>

        <button
          type="button"
          class="inline-flex items-center gap-1 rounded-lg px-3 py-2 text-sm text-slate-600 transition hover:bg-slate-100"
          @click="logout"
        >
          <LogOut class="h-4 w-4" />
          退出
        </button>
      </div>
    </div>
  </header>
</template>
