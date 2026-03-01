<script setup lang="ts">
import { computed, watch } from 'vue'
import { ChevronLeft, ChevronRight, X } from 'lucide-vue-next'

const props = defineProps<{
  open: boolean
  images: string[]
  startIndex?: number
}>()

const emit = defineEmits<{
  close: []
}>()

const index = defineModel<number>('index', { default: 0 })

const current = computed(() => props.images[index.value] || '')

function prev() {
  if (!props.images.length) {
    return
  }
  index.value = (index.value - 1 + props.images.length) % props.images.length
}

function next() {
  if (!props.images.length) {
    return
  }
  index.value = (index.value + 1) % props.images.length
}

watch(
  () => props.startIndex,
  (value) => {
    if (typeof value === 'number') {
      index.value = value
    }
  },
  { immediate: true },
)
</script>

<template>
  <Teleport to="body">
    <div v-if="open" class="fixed inset-0 z-[60] bg-black/85 px-4 py-5 sm:px-10">
      <button
        type="button"
        class="absolute right-5 top-5 rounded-full bg-white/15 p-2 text-white transition hover:bg-white/25"
        @click="emit('close')"
      >
        <X class="h-5 w-5" />
      </button>

      <div class="flex h-full items-center justify-center">
        <button
          type="button"
          class="mr-3 rounded-full bg-white/10 p-2 text-white transition hover:bg-white/20"
          @click="prev"
        >
          <ChevronLeft class="h-6 w-6" />
        </button>

        <img :src="current" alt="proof" class="max-h-[86vh] max-w-[82vw] rounded-xl object-contain" />

        <button
          type="button"
          class="ml-3 rounded-full bg-white/10 p-2 text-white transition hover:bg-white/20"
          @click="next"
        >
          <ChevronRight class="h-6 w-6" />
        </button>
      </div>

      <div class="absolute bottom-5 left-1/2 -translate-x-1/2 rounded-full bg-white/10 px-3 py-1 text-sm text-white">
        {{ index + 1 }} / {{ images.length }}
      </div>
    </div>
  </Teleport>
</template>
