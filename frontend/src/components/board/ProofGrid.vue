<script setup lang="ts">
import { apiAsset } from '@/utils/format'

defineProps<{
  proofs: string[]
  compact?: boolean
}>()

const emit = defineEmits<{
  open: [index: number]
}>()
</script>

<template>
  <div
    class="mt-2 inline-grid w-fit grid-cols-3 gap-1.5 rounded-xl border border-slate-200/80 bg-slate-50/80 p-1.5"
    :class="compact ? 'shadow-sm' : 'gap-2 p-2'"
  >
    <button
      v-for="(proof, idx) in proofs"
      :key="proof + idx"
      type="button"
      class="group relative h-16 w-16 overflow-hidden rounded-lg border border-white/80 sm:h-[70px] sm:w-[70px]"
      @click="emit('open', idx)"
    >
      <img
        :src="apiAsset(proof)"
        alt="proof"
        class="h-full w-full object-cover transition duration-300 group-hover:scale-105"
      />
      <div class="absolute inset-0 bg-black/0 transition group-hover:bg-black/10" />
    </button>
  </div>
</template>
