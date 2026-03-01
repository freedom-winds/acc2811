<script setup lang="ts">
import { computed, onBeforeUnmount, reactive, ref, watch } from 'vue'
import { ImagePlus, Trash2 } from 'lucide-vue-next'
import { useUploadQueueStore } from '@/stores/uploadQueue'
import type { ExpenseFormInput, ExpenseSubmitPayload } from '@/types/api'
import { today, toProofName } from '@/utils/format'

const props = withDefaults(
  defineProps<{
    mode?: 'create' | 'edit'
    initial?: Partial<ExpenseFormInput> & { proofs?: string[] }
    submitting?: boolean
    serverError?: string
    title?: string
    submitText?: string
  }>(),
  {
    mode: 'create',
    initial: () => ({}),
    submitting: false,
    serverError: '',
    title: '提交报销',
    submitText: '提交报销',
  },
)

const emit = defineEmits<{
  submit: [payload: ExpenseSubmitPayload]
  cancel: []
}>()

const uploadQueueStore = useUploadQueueStore()
const queueScope = `expense_form_${Math.random().toString(36).slice(2, 10)}`
uploadQueueStore.init(queueScope)

const form = reactive<ExpenseFormInput>({
  date: today(),
  payer: '',
  content: '',
  amount: '',
  remark: '',
})

const existingProofs = ref<string[]>([])
const formError = ref('')

watch(
  () => props.initial,
  (value) => {
    form.date = value.date || today()
    form.payer = value.payer || ''
    form.content = value.content || ''
    form.amount = value.amount || ''
    form.remark = value.remark || ''
    existingProofs.value = [...(value.proofs || [])]
  },
  { immediate: true, deep: true },
)

const queueItems = computed(() => uploadQueueStore.queue(queueScope))
const totalProofCount = computed(() => existingProofs.value.length + queueItems.value.length)

const payloadReady = computed(() => {
  return (
    form.date.trim().length > 0 &&
    form.content.trim().length > 0 &&
    Number(form.amount) > 0 &&
    totalProofCount.value >= 1 &&
    totalProofCount.value <= 9
  )
})

function onPickFiles(event: Event) {
  formError.value = ''
  const target = event.target as HTMLInputElement
  const files = Array.from(target.files || [])
  if (!files.length) {
    return
  }

  const imageFiles = files.filter((file) => file.type.startsWith('image/'))
  if (!imageFiles.length) {
    formError.value = '仅支持图片文件'
    return
  }

  const canAdd = 9 - totalProofCount.value
  if (canAdd <= 0) {
    formError.value = '凭证最多上传 9 张'
    return
  }

  uploadQueueStore.add(queueScope, imageFiles.slice(0, canAdd))
  if (target) {
    target.value = ''
  }
}

function removeExistingProof(index: number) {
  existingProofs.value.splice(index, 1)
}

function removeNewProof(id: string) {
  uploadQueueStore.remove(queueScope, id)
}

function validate() {
  if (!form.date.trim()) {
    return '请选择付款日期'
  }
  if (!form.content.trim()) {
    return '请填写报销内容'
  }
  if (!Number.isFinite(Number(form.amount)) || Number(form.amount) <= 0) {
    return '请输入有效金额'
  }
  if (totalProofCount.value < 1 || totalProofCount.value > 9) {
    return '凭证数量需在 1 到 9 张之间'
  }
  return ''
}

function submit() {
  const error = validate()
  formError.value = error
  if (error) {
    return
  }

  emit('submit', {
    fields: {
      ...form,
      payer: form.payer.trim(),
      content: form.content.trim(),
      amount: String(Number(form.amount).toFixed(2)),
      remark: form.remark.trim(),
    },
    retainProofs: existingProofs.value.map((path) => toProofName(path)),
    newProofFiles: uploadQueueStore.files(queueScope),
  })
}

onBeforeUnmount(() => {
  uploadQueueStore.clear(queueScope)
})
</script>

<template>
  <section class="card-surface animate-riseIn">
    <div class="mb-5 flex items-center justify-between">
      <h2 class="text-xl font-semibold">{{ title }}</h2>
      <button type="button" class="text-sm text-slate-500 hover:text-slate-700" @click="emit('cancel')">取消</button>
    </div>

    <div class="grid gap-4 sm:grid-cols-2">
      <label class="text-sm text-slate-600">
        付款日期
        <input v-model="form.date" type="date" class="mt-1 w-full rounded-xl border-slate-200" />
      </label>

      <label class="text-sm text-slate-600">
        付款人（可留空）
        <input v-model="form.payer" type="text" class="mt-1 w-full rounded-xl border-slate-200" placeholder="默认当前用户" />
      </label>

      <label class="text-sm text-slate-600 sm:col-span-2">
        报销内容
        <input v-model="form.content" type="text" class="mt-1 w-full rounded-xl border-slate-200" placeholder="例如：打印资料、购买活动道具" />
      </label>

      <label class="text-sm text-slate-600 sm:col-span-2">
        报销金额（元）
        <input
          v-model="form.amount"
          type="number"
          min="0"
          step="0.01"
          class="mt-1 w-full rounded-xl border-slate-200"
          placeholder="0.00"
        />
      </label>

      <label class="text-sm text-slate-600 sm:col-span-2">
        备注（可选）
        <textarea
          v-model="form.remark"
          rows="2"
          class="mt-1 w-full rounded-xl border-slate-200"
          placeholder="可以为空"
        />
      </label>
    </div>

    <div class="mt-5 rounded-xl border border-dashed border-slate-300 p-4">
      <div class="flex items-center justify-between">
        <p class="text-sm text-slate-600">付款凭证（{{ totalProofCount }}/9）</p>
        <label class="action-btn cursor-pointer">
          <ImagePlus class="mr-1 h-4 w-4" />
          选择图片
          <input class="hidden" type="file" accept="image/*" multiple @change="onPickFiles" />
        </label>
      </div>

      <div v-if="totalProofCount" class="mt-3 grid grid-cols-3 gap-2 sm:grid-cols-4">
        <div
          v-for="(proof, index) in existingProofs"
          :key="proof + index"
          class="group relative overflow-hidden rounded-lg border border-slate-200"
        >
          <img :src="proof" alt="proof" class="aspect-square h-full w-full object-cover" />
          <button
            type="button"
            class="absolute right-1 top-1 rounded bg-black/60 p-1 text-white opacity-0 transition group-hover:opacity-100"
            @click="removeExistingProof(index)"
          >
            <Trash2 class="h-3.5 w-3.5" />
          </button>
        </div>

        <div
          v-for="item in queueItems"
          :key="item.id"
          class="group relative overflow-hidden rounded-lg border border-slate-200"
        >
          <img :src="item.previewUrl" alt="preview" class="aspect-square h-full w-full object-cover" />
          <button
            type="button"
            class="absolute right-1 top-1 rounded bg-black/60 p-1 text-white opacity-0 transition group-hover:opacity-100"
            @click="removeNewProof(item.id)"
          >
            <Trash2 class="h-3.5 w-3.5" />
          </button>
        </div>
      </div>
    </div>

    <p v-if="formError || serverError" class="mt-3 text-sm text-rose-500">{{ formError || serverError }}</p>

    <div class="mt-5 flex justify-end">
      <button
        type="button"
        class="rounded-xl bg-accent-500 px-4 py-2 text-sm font-medium text-white transition hover:bg-accent-600 disabled:cursor-not-allowed disabled:opacity-60"
        :disabled="!payloadReady || submitting"
        @click="submit"
      >
        {{ submitting ? '提交中...' : submitText }}
      </button>
    </div>
  </section>
</template>
