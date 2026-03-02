<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useIntersectionObserver } from '@vueuse/core'
import { Edit3, RotateCcw, CheckCircle2, XCircle, Trash2, Plus } from 'lucide-vue-next'
import ProofGrid from '@/components/board/ProofGrid.vue'
import LightboxGallery from '@/components/common/LightboxGallery.vue'
import ConfirmDialog from '@/components/common/ConfirmDialog.vue'
import ExpenseForm from '@/components/forms/ExpenseForm.vue'
import { useAuthStore } from '@/stores/auth'
import { useFundStore } from '@/stores/fund'
import { fundsApi } from '@/api/services'
import type { BoardRecord, ExpenseRecord, ExpenseStatus, ExpenseSubmitPayload } from '@/types/api'
import { apiAsset, currency, parseApiError, toDateLabel } from '@/utils/format'

const router = useRouter()
const authStore = useAuthStore()
const fundStore = useFundStore()

const loadingError = ref('')
const actionError = ref('')
const actionLoading = ref(false)

const sentinel = ref<HTMLElement | null>(null)

const galleryOpen = ref(false)
const galleryImages = ref<string[]>([])
const galleryIndex = ref(0)

const editModalOpen = ref(false)
const editingExpense = ref<ExpenseRecord | null>(null)
const editSubmitting = ref(false)
const editError = ref('')

const deleteConfirmOpen = ref(false)
const deleting = ref(false)
const deletingRecord = ref<BoardRecord | null>(null)

const canSubmitExpense = computed(() => authStore.role === 'admin' || authStore.role === 'super')
const isSuper = computed(() => authStore.role === 'super')

const rows = computed(() => fundStore.records)

function statusText(status: ExpenseStatus) {
  if (status === 0) return '待处理'
  if (status === 1) return '已报销'
  return '已拒绝'
}

function statusClass(status: ExpenseStatus) {
  if (status === 1) return 'bg-emerald-50 text-emerald-600 border-emerald-200'
  if (status === 2) return 'bg-rose-50 text-rose-600 border-rose-200'
  return 'bg-amber-50 text-amber-600 border-amber-200'
}

async function loadBoard(reset = true) {
  loadingError.value = ''
  try {
    await fundStore.fetchBoard(reset)
  } catch (error) {
    loadingError.value = parseApiError(error)
  }
}

function openGallery(proofs: string[], start: number) {
  galleryImages.value = proofs.map((item) => apiAsset(item))
  galleryIndex.value = start
  galleryOpen.value = true
}

function openEdit(record: ExpenseRecord) {
  editError.value = ''
  editingExpense.value = record
  editModalOpen.value = true
}

async function submitEdit(payload: ExpenseSubmitPayload) {
  if (!editingExpense.value) {
    return
  }

  editSubmitting.value = true
  editError.value = ''

  const form = new FormData()
  form.append('date', payload.fields.date)
  form.append('payer', payload.fields.payer)
  form.append('content', payload.fields.content)
  form.append('amount', payload.fields.amount)
  form.append('remark', payload.fields.remark)

  for (const keep of payload.retainProofs) {
    form.append('retain_proofs', keep)
  }
  for (const file of payload.newProofFiles) {
    form.append('proofs', file)
  }

  try {
    const updated = await fundsApi.updateExpense(editingExpense.value.id, form)
    fundStore.updateExpenseInList(updated)
    await fundStore.refreshBalance()
    editModalOpen.value = false
    editingExpense.value = null
  } catch (error) {
    editError.value = parseApiError(error)
  } finally {
    editSubmitting.value = false
  }
}

async function patchStatus(id: number, status: ExpenseStatus) {
  actionError.value = ''
  actionLoading.value = true
  try {
    await fundStore.patchExpenseStatus(id, status)
  } catch (error) {
    actionError.value = parseApiError(error)
  } finally {
    actionLoading.value = false
  }
}

function requestDelete(record: BoardRecord) {
  deletingRecord.value = record
  deleteConfirmOpen.value = true
}

async function confirmDelete() {
  if (!deletingRecord.value) {
    return
  }

  deleting.value = true
  actionError.value = ''
  try {
    await fundsApi.deleteRecord(deletingRecord.value.type, deletingRecord.value.id)
    fundStore.removeRecord(deletingRecord.value.type, deletingRecord.value.id)
    await fundStore.refreshBalance()
  } catch (error) {
    actionError.value = parseApiError(error)
  } finally {
    deleting.value = false
    deleteConfirmOpen.value = false
    deletingRecord.value = null
  }
}

useIntersectionObserver(sentinel, ([entry]) => {
  if (!entry?.isIntersecting) {
    return
  }
  if (fundStore.loading || fundStore.loadingMore || !fundStore.hasMore) {
    return
  }
  loadBoard(false)
})

onMounted(() => {
  if (!rows.value.length) {
    loadBoard(true)
  }
})
</script>

<template>
  <div class="space-y-5">
    <section class="card-surface">
      <div class="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 class="text-2xl font-bold text-slate-900">班费公示板</h1>
          <p class="mt-1 text-sm text-slate-500">按日期倒序展示收入与支出（已拒绝项自动隐藏）</p>
        </div>

        <div class="flex items-center gap-2">
          <button
            v-if="canSubmitExpense"
            type="button"
            class="inline-flex items-center gap-1 rounded-xl bg-accent-500 px-4 py-2 text-sm font-medium text-white hover:bg-accent-600"
            @click="router.push({ name: 'expense-submit' })"
          >
            <Plus class="h-4 w-4" />
            提交报销
          </button>
          <button type="button" class="action-btn" @click="loadBoard(true)">刷新</button>
        </div>
      </div>

      <p v-if="loadingError" class="mt-3 text-sm text-rose-500">{{ loadingError }}</p>
      <p v-if="actionError" class="mt-3 text-sm text-rose-500">{{ actionError }}</p>
    </section>

    <section class="relative pl-4 sm:pl-6">
      <div class="absolute left-0 top-0 h-full w-px bg-gradient-to-b from-accent-300 to-transparent" />

      <article v-for="item in rows" :key="`${item.type}_${item.id}`" class="relative mb-3 rounded-2xl border border-white/70 bg-white/85 p-3.5 shadow-sm">
        <div class="absolute -left-[1.03rem] top-6 h-2.5 w-2.5 rounded-full bg-accent-500 ring-4 ring-accent-100" />

        <div class="flex flex-wrap items-start justify-between gap-3">
          <div>
            <div class="flex flex-wrap items-center gap-2">
              <h3 class="text-base font-semibold text-slate-900">
                {{ item.type === 'expense' ? item.content : item.summary }}
              </h3>
              <span
                v-if="item.type === 'expense'"
                class="rounded-full border px-2 py-0.5 text-xs"
                :class="statusClass(item.status)"
              >
                {{ statusText(item.status) }}
              </span>
              <span
                v-else-if="item.type === 'collect'"
                class="rounded-full border border-sky-200 bg-sky-50 px-2 py-0.5 text-xs text-sky-600"
              >
                收班费
              </span>
              <span
                v-else
                class="rounded-full border border-violet-200 bg-violet-50 px-2 py-0.5 text-xs text-violet-600"
              >
                收入 {{ item.income_type === 'online' ? '线上' : '线下' }}
              </span>
            </div>
            <p class="mt-1 text-sm text-slate-500">{{ toDateLabel(item.date) }}</p>
            <p v-if="item.type === 'expense'" class="mt-1 text-sm text-slate-600">付款人：{{ item.payer }}</p>
            <p v-if="item.type === 'expense' && item.remark" class="mt-1 text-sm text-slate-500">备注：{{ item.remark }}</p>
          </div>

          <div class="text-right">
            <p class="text-lg font-semibold" :class="item.type === 'expense' ? 'text-rose-500' : 'text-emerald-600'">
              {{ item.type === 'expense' ? '-' : '+' }}{{ currency(item.amount) }}
            </p>
            <p v-if="item.type === 'collect'" class="text-xs text-slate-500">
              {{ item.attendees }} 人 × {{ item.per_capita }}
            </p>
          </div>
        </div>

        <div v-if="item.type === 'expense' && item.proofs.length" class="mt-2 flex flex-wrap items-end gap-2">
          <ProofGrid
            :proofs="item.proofs"
            compact
            @open="(idx) => openGallery(item.proofs, idx)"
          />
          <span class="text-xs text-slate-500">共 {{ item.proofs.length }} 张，点击可查看原图</span>
        </div>

        <div class="mt-3 flex flex-wrap gap-2" v-if="isSuper">
          <template v-if="item.type === 'expense'">
            <button type="button" class="action-btn" @click="openEdit(item)">
              <Edit3 class="mr-1 h-4 w-4" />
              修改
            </button>
            <button
              v-if="item.status !== 1"
              type="button"
              class="action-btn"
              :disabled="actionLoading"
              @click="patchStatus(item.id, 1)"
            >
              <CheckCircle2 class="mr-1 h-4 w-4" />
              设为报销
            </button>
            <button
              v-if="item.status !== 2"
              type="button"
              class="action-btn"
              :disabled="actionLoading"
              @click="patchStatus(item.id, 2)"
            >
              <XCircle class="mr-1 h-4 w-4" />
              拒绝报销
            </button>
            <button
              v-if="item.status !== 0"
              type="button"
              class="action-btn"
              :disabled="actionLoading"
              @click="patchStatus(item.id, 0)"
            >
              <RotateCcw class="mr-1 h-4 w-4" />
              撤销
            </button>
          </template>

          <button
            type="button"
            class="inline-flex items-center gap-1 rounded-lg border border-rose-200 px-3 py-1.5 text-sm text-rose-500 transition hover:bg-rose-50"
            @click="requestDelete(item)"
          >
            <Trash2 class="h-4 w-4" />
            彻底删除
          </button>
        </div>
      </article>

      <div ref="sentinel" class="h-8" />
      <p v-if="fundStore.loadingMore" class="text-center text-sm text-slate-500">加载更多...</p>
      <p v-if="!fundStore.hasMore && rows.length > 0" class="text-center text-sm text-slate-400">已加载全部记录</p>
      <p v-if="!rows.length && !fundStore.loading" class="text-center text-sm text-slate-500">暂无记录</p>
    </section>

    <Teleport to="body">
      <div v-if="editModalOpen && editingExpense" class="fixed inset-0 z-50 overflow-y-auto bg-slate-900/45 px-4 py-6">
        <div class="mx-auto w-full max-w-3xl">
          <ExpenseForm
            mode="edit"
            title="修改报销"
            submit-text="保存修改"
            :submitting="editSubmitting"
            :server-error="editError"
            :initial="{
              date: editingExpense.date,
              payer: editingExpense.payer,
              content: editingExpense.content,
              amount: String(Number(editingExpense.amount).toFixed(2)),
              remark: editingExpense.remark,
              proofs: editingExpense.proofs.map((item) => apiAsset(item)),
            }"
            @submit="submitEdit"
            @cancel="editModalOpen = false"
          />
        </div>
      </div>
    </Teleport>

    <LightboxGallery v-model:index="galleryIndex" :open="galleryOpen" :images="galleryImages" @close="galleryOpen = false" />

    <ConfirmDialog
      :open="deleteConfirmOpen"
      title="彻底删除记录？"
      description="删除后不可恢复，凭证图片也会一并移除。"
      :loading="deleting"
      @cancel="deleteConfirmOpen = false"
      @confirm="confirmDelete"
    />
  </div>
</template>
