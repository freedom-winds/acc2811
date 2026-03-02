<script setup lang="ts">
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { Edit3, RotateCcw, CheckCircle2, XCircle, Trash2, ChevronLeft, ChevronRight } from 'lucide-vue-next'
import ProofGrid from '@/components/board/ProofGrid.vue'
import LightboxGallery from '@/components/common/LightboxGallery.vue'
import ConfirmDialog from '@/components/common/ConfirmDialog.vue'
import ExpenseForm from '@/components/forms/ExpenseForm.vue'
import { fundsApi } from '@/api/services'
import { useFundStore } from '@/stores/fund'
import type {
  BoardRecord,
  CollectRecord,
  ExpenseRecord,
  ExpenseStatus,
  ExpenseSubmitPayload,
  IncomeRecord,
} from '@/types/api'
import { apiAsset, clampMoney, currency, parseApiError, toDateLabel, today } from '@/utils/format'

const fundStore = useFundStore()

const records = ref<BoardRecord[]>([])
const page = ref(1)
const pageSize = ref(25)
const totalPages = ref(1)
const loading = ref(false)
const pageError = ref('')
const actionError = ref('')

const typeFilter = ref<'all' | 'collect' | 'income' | 'expense'>('all')
const expenseStatusFilter = ref<'all' | '0' | '1' | '2'>('all')

const actionLoading = ref(false)

const galleryOpen = ref(false)
const galleryImages = ref<string[]>([])
const galleryIndex = ref(0)

const deleteConfirmOpen = ref(false)
const deleting = ref(false)
const deletingRecord = ref<BoardRecord | null>(null)

const editExpenseOpen = ref(false)
const editingExpense = ref<ExpenseRecord | null>(null)
const editExpenseSubmitting = ref(false)
const editExpenseError = ref('')

const editIncomeOpen = ref(false)
const incomeForm = reactive({
  id: 0,
  date: today(),
  amount: '',
  income_type: 'online' as 'online' | 'offline',
})
const editIncomeSaving = ref(false)
const editIncomeError = ref('')

const editCollectOpen = ref(false)
const collectForm = reactive({
  id: 0,
  date: today(),
  attendees: '1',
  per_capita: '',
  online_amount: '',
  offline_amount: '',
  lastEdited: 'online' as 'online' | 'offline',
})
const editCollectSaving = ref(false)
const editCollectError = ref('')

function isExpense(item: BoardRecord): item is ExpenseRecord {
  return item.type === 'expense'
}

function isIncome(item: BoardRecord): item is IncomeRecord {
  return item.type === 'income'
}

function isCollect(item: BoardRecord): item is CollectRecord {
  return item.type === 'collect'
}

const displayRows = computed(() => {
  return records.value.filter((item) => {
    if (typeFilter.value !== 'all' && item.type !== typeFilter.value) {
      return false
    }

    if (item.type === 'expense' && expenseStatusFilter.value !== 'all') {
      return String(item.status) === expenseStatusFilter.value
    }

    return true
  })
})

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

async function loadRecords(targetPage = page.value) {
  loading.value = true
  pageError.value = ''
  try {
    const payload = await fundsApi.records(targetPage, pageSize.value)
    records.value = payload.list
    totalPages.value = Math.max(payload.total_pages || 1, 1)
    page.value = targetPage
  } catch (error) {
    pageError.value = parseApiError(error)
  } finally {
    loading.value = false
  }
}

function openGallery(proofs: string[], index: number) {
  galleryImages.value = proofs.map((item) => apiAsset(item))
  galleryIndex.value = index
  galleryOpen.value = true
}

async function patchStatus(id: number, status: ExpenseStatus) {
  actionLoading.value = true
  actionError.value = ''
  try {
    await fundsApi.updateExpenseStatus(id, status)
    await Promise.all([loadRecords(page.value), fundStore.fetchBoard(true), fundStore.refreshBalance()])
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
    await Promise.all([loadRecords(page.value), fundStore.fetchBoard(true), fundStore.refreshBalance()])

    if (!records.value.length && page.value > 1) {
      await loadRecords(page.value - 1)
    }
  } catch (error) {
    actionError.value = parseApiError(error)
  } finally {
    deleting.value = false
    deleteConfirmOpen.value = false
    deletingRecord.value = null
  }
}

function openExpenseEditor(item: ExpenseRecord) {
  editingExpense.value = item
  editExpenseError.value = ''
  editExpenseOpen.value = true
}

async function submitExpenseEdit(payload: ExpenseSubmitPayload) {
  if (!editingExpense.value) {
    return
  }

  editExpenseSubmitting.value = true
  editExpenseError.value = ''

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
    await fundsApi.updateExpense(editingExpense.value.id, form)
    editExpenseOpen.value = false
    editingExpense.value = null
    await Promise.all([loadRecords(page.value), fundStore.fetchBoard(true), fundStore.refreshBalance()])
  } catch (error) {
    editExpenseError.value = parseApiError(error)
  } finally {
    editExpenseSubmitting.value = false
  }
}

function openIncomeEditor(item: IncomeRecord) {
  incomeForm.id = item.id
  incomeForm.date = item.date
  incomeForm.amount = String(Number(item.amount).toFixed(2))
  incomeForm.income_type = item.income_type
  editIncomeError.value = ''
  editIncomeOpen.value = true
}

async function saveIncomeEdit() {
  if (!incomeForm.id) {
    return
  }
  if (Number(incomeForm.amount) <= 0) {
    editIncomeError.value = '金额必须大于 0'
    return
  }

  editIncomeSaving.value = true
  editIncomeError.value = ''
  try {
    await fundsApi.updateIncome(incomeForm.id, {
      date: incomeForm.date,
      amount: Number(incomeForm.amount).toFixed(2),
      income_type: incomeForm.income_type,
    })
    editIncomeOpen.value = false
    await Promise.all([loadRecords(page.value), fundStore.fetchBoard(true), fundStore.refreshBalance()])
  } catch (error) {
    editIncomeError.value = parseApiError(error)
  } finally {
    editIncomeSaving.value = false
  }
}

watch(
  () => [collectForm.attendees, collectForm.per_capita],
  () => {
    const attendees = Number(collectForm.attendees)
    const perCapita = Number(collectForm.per_capita)
    if (!Number.isFinite(attendees) || !Number.isFinite(perCapita) || attendees <= 0 || perCapita <= 0) {
      return
    }

    const total = attendees * perCapita
    if (collectForm.lastEdited === 'online') {
      const online = Number(collectForm.online_amount || 0)
      collectForm.offline_amount = Math.max(total - online, 0).toFixed(2)
    } else {
      const offline = Number(collectForm.offline_amount || 0)
      collectForm.online_amount = Math.max(total - offline, 0).toFixed(2)
    }
  },
)

function syncCollectFromOnline() {
  collectForm.lastEdited = 'online'
  collectForm.online_amount = clampMoney(collectForm.online_amount)
  const total = Number(collectForm.attendees) * Number(collectForm.per_capita)
  if (total <= 0) {
    return
  }
  const online = Number(collectForm.online_amount || 0)
  collectForm.offline_amount = Math.max(total - online, 0).toFixed(2)
}

function syncCollectFromOffline() {
  collectForm.lastEdited = 'offline'
  collectForm.offline_amount = clampMoney(collectForm.offline_amount)
  const total = Number(collectForm.attendees) * Number(collectForm.per_capita)
  if (total <= 0) {
    return
  }
  const offline = Number(collectForm.offline_amount || 0)
  collectForm.online_amount = Math.max(total - offline, 0).toFixed(2)
}

function openCollectEditor(item: CollectRecord) {
  collectForm.id = item.id
  collectForm.date = item.date
  collectForm.attendees = String(item.attendees)
  collectForm.per_capita = String(Number(item.per_capita).toFixed(2))
  collectForm.online_amount = String(Number(item.online_amount).toFixed(2))
  collectForm.offline_amount = String(Number(item.offline_amount).toFixed(2))
  collectForm.lastEdited = 'online'
  editCollectError.value = ''
  editCollectOpen.value = true
}

async function saveCollectEdit() {
  if (!collectForm.id) {
    return
  }

  const attendees = Number(collectForm.attendees)
  const perCapita = Number(collectForm.per_capita)
  const online = Number(collectForm.online_amount)
  const offline = Number(collectForm.offline_amount)

  if (attendees <= 0 || perCapita <= 0) {
    editCollectError.value = '人数和人均必须大于 0'
    return
  }

  if (Math.abs(online + offline - attendees * perCapita) > 0.01) {
    editCollectError.value = '线上 + 线下 必须等于 人数 × 人均'
    return
  }

  editCollectSaving.value = true
  editCollectError.value = ''
  try {
    await fundsApi.updateCollect(collectForm.id, {
      date: collectForm.date,
      attendees,
      per_capita: perCapita.toFixed(2),
      online_amount: online.toFixed(2),
      offline_amount: offline.toFixed(2),
    })
    editCollectOpen.value = false
    await Promise.all([loadRecords(page.value), fundStore.fetchBoard(true), fundStore.refreshBalance()])
  } catch (error) {
    editCollectError.value = parseApiError(error)
  } finally {
    editCollectSaving.value = false
  }
}

onMounted(() => {
  loadRecords(1)
})
</script>

<template>
  <div class="space-y-5">
    <section class="card-surface">
      <div class="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 class="text-xl font-semibold">全量收支总表（Super）</h1>
          <p class="mt-1 text-sm text-slate-500">包含待处理/已报销/已拒绝，支持一览和直接管理。</p>
        </div>

        <div class="flex flex-wrap items-center gap-2">
          <select v-model="typeFilter" class="rounded-xl border-slate-200 text-sm">
            <option value="all">全部类型</option>
            <option value="collect">收班费</option>
            <option value="income">收入</option>
            <option value="expense">支出报销</option>
          </select>
          <select v-model="expenseStatusFilter" class="rounded-xl border-slate-200 text-sm">
            <option value="all">全部状态</option>
            <option value="0">待处理</option>
            <option value="1">已报销</option>
            <option value="2">已拒绝</option>
          </select>
          <button type="button" class="action-btn" @click="loadRecords(page)">刷新</button>
        </div>
      </div>

      <p v-if="pageError" class="mt-3 text-sm text-rose-500">{{ pageError }}</p>
      <p v-if="actionError" class="mt-3 text-sm text-rose-500">{{ actionError }}</p>
    </section>

    <section class="card-surface overflow-x-auto">
      <table class="w-full min-w-[1080px] border-collapse text-left text-sm">
        <thead>
          <tr class="border-b border-slate-200 text-slate-500">
            <th class="py-2 pr-3">日期</th>
            <th class="py-2 pr-3">类型</th>
            <th class="py-2 pr-3">内容</th>
            <th class="py-2 pr-3">金额</th>
            <th class="py-2 pr-3">状态</th>
            <th class="py-2 pr-3">凭证</th>
            <th class="py-2">操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="item in displayRows" :key="`${item.type}_${item.id}`" class="border-b border-slate-100 align-top">
            <td class="py-3 pr-3 text-slate-600">{{ toDateLabel(item.date) }}</td>
            <td class="py-3 pr-3">
              <span v-if="item.type === 'collect'" class="rounded-full border border-sky-200 bg-sky-50 px-2 py-0.5 text-xs text-sky-600">收班费</span>
              <span v-else-if="item.type === 'income'" class="rounded-full border border-violet-200 bg-violet-50 px-2 py-0.5 text-xs text-violet-600">
                收入 {{ item.income_type === 'online' ? '线上' : '线下' }}
              </span>
              <span v-else class="rounded-full border border-slate-200 bg-slate-50 px-2 py-0.5 text-xs text-slate-600">支出报销</span>
            </td>

            <td class="py-3 pr-3">
              <div v-if="item.type === 'collect'" class="space-y-1 text-slate-700">
                <p class="font-medium">{{ item.summary }}</p>
                <p class="text-xs text-slate-500">{{ item.attendees }} 人 × {{ item.per_capita }}</p>
                <p class="text-xs text-slate-500">线上 {{ item.online_amount }} / 线下 {{ item.offline_amount }}</p>
              </div>
              <div v-else-if="item.type === 'income'" class="space-y-1 text-slate-700">
                <p class="font-medium">{{ item.summary }}</p>
              </div>
              <div v-else class="space-y-1 text-slate-700">
                <p class="font-medium">{{ item.content }}</p>
                <p class="text-xs text-slate-500">付款人：{{ item.payer }}</p>
                <p v-if="item.remark" class="text-xs text-slate-500">备注：{{ item.remark }}</p>
              </div>
            </td>

            <td class="py-3 pr-3 font-semibold" :class="item.type === 'expense' ? 'text-rose-500' : 'text-emerald-600'">
              {{ item.type === 'expense' ? '-' : '+' }}{{ currency(item.amount) }}
            </td>

            <td class="py-3 pr-3">
              <span
                v-if="item.type === 'expense'"
                class="rounded-full border px-2 py-0.5 text-xs"
                :class="statusClass(item.status)"
              >
                {{ statusText(item.status) }}
              </span>
              <span v-else class="text-xs text-slate-400">-</span>
            </td>

            <td class="py-3 pr-3">
              <ProofGrid
                v-if="isExpense(item) && item.proofs.length"
                :proofs="item.proofs"
                compact
                @open="(idx) => openGallery(item.proofs, idx)"
              />
              <span v-else class="text-xs text-slate-400">-</span>
            </td>

            <td class="py-3">
              <div class="flex flex-wrap gap-2">
                <button
                  v-if="isExpense(item)"
                  type="button"
                  class="action-btn"
                  @click="openExpenseEditor(item)"
                >
                  <Edit3 class="mr-1 h-4 w-4" />修改
                </button>

                <button
                  v-if="isIncome(item)"
                  type="button"
                  class="action-btn"
                  @click="openIncomeEditor(item)"
                >
                  <Edit3 class="mr-1 h-4 w-4" />修改
                </button>

                <button
                  v-if="isCollect(item)"
                  type="button"
                  class="action-btn"
                  @click="openCollectEditor(item)"
                >
                  <Edit3 class="mr-1 h-4 w-4" />修改
                </button>

                <template v-if="isExpense(item)">
                  <button
                    v-if="item.status !== 1"
                    type="button"
                    class="action-btn"
                    :disabled="actionLoading"
                    @click="patchStatus(item.id, 1)"
                  >
                    <CheckCircle2 class="mr-1 h-4 w-4" />设为报销
                  </button>
                  <button
                    v-if="item.status !== 2"
                    type="button"
                    class="action-btn"
                    :disabled="actionLoading"
                    @click="patchStatus(item.id, 2)"
                  >
                    <XCircle class="mr-1 h-4 w-4" />拒绝报销
                  </button>
                  <button
                    v-if="item.status !== 0"
                    type="button"
                    class="action-btn"
                    :disabled="actionLoading"
                    @click="patchStatus(item.id, 0)"
                  >
                    <RotateCcw class="mr-1 h-4 w-4" />撤销
                  </button>
                </template>

                <button
                  type="button"
                  class="inline-flex items-center gap-1 rounded-lg border border-rose-200 px-3 py-1.5 text-sm text-rose-500 transition hover:bg-rose-50"
                  @click="requestDelete(item)"
                >
                  <Trash2 class="h-4 w-4" />彻底删除
                </button>
              </div>
            </td>
          </tr>

          <tr v-if="!displayRows.length && !loading">
            <td colspan="7" class="py-8 text-center text-sm text-slate-500">当前条件下无记录</td>
          </tr>
        </tbody>
      </table>

      <div class="mt-4 flex items-center justify-end gap-2">
        <button
          type="button"
          class="action-btn"
          :disabled="loading || page <= 1"
          @click="loadRecords(page - 1)"
        >
          <ChevronLeft class="h-4 w-4" />上一页
        </button>
        <span class="px-2 text-sm text-slate-500">第 {{ page }} / {{ totalPages }} 页</span>
        <button
          type="button"
          class="action-btn"
          :disabled="loading || page >= totalPages"
          @click="loadRecords(page + 1)"
        >
          下一页<ChevronRight class="h-4 w-4" />
        </button>
      </div>
    </section>

    <Teleport to="body">
      <div v-if="editExpenseOpen && editingExpense" class="fixed inset-0 z-50 overflow-y-auto bg-slate-900/45 px-4 py-6">
        <div class="mx-auto w-full max-w-3xl">
          <ExpenseForm
            mode="edit"
            title="修改支出报销"
            submit-text="保存修改"
            :submitting="editExpenseSubmitting"
            :server-error="editExpenseError"
            :initial="{
              date: editingExpense.date,
              payer: editingExpense.payer,
              content: editingExpense.content,
              amount: String(Number(editingExpense.amount).toFixed(2)),
              remark: editingExpense.remark,
              proofs: editingExpense.proofs.map((item) => apiAsset(item)),
            }"
            @submit="submitExpenseEdit"
            @cancel="editExpenseOpen = false"
          />
        </div>
      </div>

      <div v-if="editIncomeOpen" class="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/45 px-4">
        <section class="w-full max-w-lg rounded-2xl bg-white p-6 shadow-2xl">
          <div class="mb-4 flex items-center justify-between">
            <h2 class="text-lg font-semibold">修改收入</h2>
            <button type="button" class="text-sm text-slate-500" @click="editIncomeOpen = false">关闭</button>
          </div>

          <div class="grid gap-3 sm:grid-cols-2">
            <label class="text-sm text-slate-600">
              日期
              <input v-model="incomeForm.date" type="date" class="mt-1 w-full rounded-xl border-slate-200" />
            </label>
            <label class="text-sm text-slate-600">
              类型
              <select v-model="incomeForm.income_type" class="mt-1 w-full rounded-xl border-slate-200">
                <option value="online">线上</option>
                <option value="offline">线下</option>
              </select>
            </label>
            <label class="text-sm text-slate-600 sm:col-span-2">
              金额
              <input v-model="incomeForm.amount" type="number" step="0.01" min="0" class="mt-1 w-full rounded-xl border-slate-200" />
            </label>
          </div>

          <p v-if="editIncomeError" class="mt-3 text-sm text-rose-500">{{ editIncomeError }}</p>

          <div class="mt-5 flex justify-end gap-2">
            <button type="button" class="action-btn" @click="editIncomeOpen = false">取消</button>
            <button
              type="button"
              class="rounded-xl bg-accent-500 px-4 py-2 text-sm font-medium text-white hover:bg-accent-600 disabled:cursor-not-allowed disabled:opacity-60"
              :disabled="editIncomeSaving"
              @click="saveIncomeEdit"
            >
              {{ editIncomeSaving ? '保存中...' : '保存修改' }}
            </button>
          </div>
        </section>
      </div>

      <div v-if="editCollectOpen" class="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/45 px-4">
        <section class="w-full max-w-2xl rounded-2xl bg-white p-6 shadow-2xl">
          <div class="mb-4 flex items-center justify-between">
            <h2 class="text-lg font-semibold">修改收班费</h2>
            <button type="button" class="text-sm text-slate-500" @click="editCollectOpen = false">关闭</button>
          </div>

          <div class="grid gap-3 sm:grid-cols-2">
            <label class="text-sm text-slate-600">
              日期
              <input v-model="collectForm.date" type="date" class="mt-1 w-full rounded-xl border-slate-200" />
            </label>
            <label class="text-sm text-slate-600">
              人数
              <input v-model="collectForm.attendees" type="number" min="1" class="mt-1 w-full rounded-xl border-slate-200" />
            </label>
            <label class="text-sm text-slate-600">
              人均
              <input v-model="collectForm.per_capita" type="number" step="0.01" min="0" class="mt-1 w-full rounded-xl border-slate-200" />
            </label>
            <label class="text-sm text-slate-600">
              线上收入
              <input
                v-model="collectForm.online_amount"
                type="number"
                step="0.01"
                min="0"
                class="mt-1 w-full rounded-xl border-slate-200"
                @input="syncCollectFromOnline"
              />
            </label>
            <label class="text-sm text-slate-600 sm:col-span-2">
              线下收入
              <input
                v-model="collectForm.offline_amount"
                type="number"
                step="0.01"
                min="0"
                class="mt-1 w-full rounded-xl border-slate-200"
                @input="syncCollectFromOffline"
              />
            </label>
          </div>

          <p v-if="editCollectError" class="mt-3 text-sm text-rose-500">{{ editCollectError }}</p>

          <div class="mt-5 flex justify-end gap-2">
            <button type="button" class="action-btn" @click="editCollectOpen = false">取消</button>
            <button
              type="button"
              class="rounded-xl bg-accent-500 px-4 py-2 text-sm font-medium text-white hover:bg-accent-600 disabled:cursor-not-allowed disabled:opacity-60"
              :disabled="editCollectSaving"
              @click="saveCollectEdit"
            >
              {{ editCollectSaving ? '保存中...' : '保存修改' }}
            </button>
          </div>
        </section>
      </div>
    </Teleport>

    <LightboxGallery v-model:index="galleryIndex" :open="galleryOpen" :images="galleryImages" @close="galleryOpen = false" />

    <ConfirmDialog
      :open="deleteConfirmOpen"
      title="彻底删除记录？"
      description="删除后不可恢复，请谨慎操作。"
      :loading="deleting"
      @cancel="deleteConfirmOpen = false"
      @confirm="confirmDelete"
    />
  </div>
</template>
