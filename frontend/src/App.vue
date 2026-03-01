<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import TopNavBar from '@/components/layout/TopNavBar.vue'

const route = useRoute()
const hideTopBar = computed(() => Boolean(route.meta.hideTopBar))
</script>

<template>
  <div class="min-h-screen bg-surface text-ink">
    <div class="pointer-events-none fixed inset-0 -z-10 overflow-hidden">
      <div class="absolute left-1/2 top-[-180px] h-[420px] w-[900px] -translate-x-1/2 rounded-full bg-gradient-to-r from-warm-200 via-accent-100 to-sky-100 blur-3xl" />
      <div class="absolute right-[-120px] top-1/3 h-64 w-64 rounded-full bg-warm-100/80 blur-3xl" />
    </div>

    <TopNavBar v-if="!hideTopBar" />

    <main class="mx-auto w-full max-w-6xl px-4 pb-10 pt-6 sm:px-6 sm:pt-8">
      <RouterView />
    </main>
  </div>
</template>
