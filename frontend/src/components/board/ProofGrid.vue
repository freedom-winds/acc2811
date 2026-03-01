<script setup lang="ts">
import { apiAsset } from '@/utils/format'

const props = defineProps<{
  proofs: string[]
}>()

const emit = defineEmits<{
  open: [index: number]
}>()

function proofClass(size: number) {
  if (size === 1) return 'col-span-3 row-span-3'
  if (size === 2) return 'col-span-2'
  if (size === 4) return 'col-span-1'
  return 'col-span-1'
}
</script>

<template>
  <div class="mt-3 grid grid-cols-3 gap-2" :class="proofs.length === 2 ? 'grid-rows-1' : ''">
    <button
      v-for="(proof, idx) in proofs"
      :key="proof + idx"
      type="button"
      class="group relative overflow-hidden rounded-xl border border-slate-200"
      :class="proofClass(proofs.length)"
      @click="emit('open', idx)"
    >
      <img
        :src="apiAsset(proof)"
        alt="proof"
        class="aspect-square h-full w-full object-cover transition duration-300 group-hover:scale-105"
      />
      <div class="absolute inset-0 bg-black/0 transition group-hover:bg-black/10" />
    </button>
  </div>
</template>
