<script setup lang="ts">
import { computed, onMounted, reactive, ref, watch } from 'vue'
import dayjs from 'dayjs'
import { usersApi, fundsApi, exportApi } from '@/api/services'
import { useUsersStore } from '@/stores/users'
import { useFundStore } from '@/stores/fund'
import { clampMoney, currency, parseApiError, today } from '@/utils/format'

const usersStore = useUsersStore()
const fundStore = useFundStore()

const incomeForm = reactive({
  id: 0,
  date: today(),
  amount: '',
  income_type: 'online' as 'online' | 'offline',
})

const collectForm = reactive({
  id: 0,
  date: today(),
  attendees: '0',
  per_capita: '',
  online_amount: '',
  offline_amount: '',
  lastEdited: 'online' as 'online' | 'offline',
})

const dateRange = reactive({
  start: dayjs().startOf('month').format('YYYY-MM-DD'),
  end: today(),
})

const loadingUsers = ref(false)
const savingIncome = ref(false)
const savingCollect = ref(false)
const exporting = ref(false)
const actionError = ref('')

const incomeRecords = computed(() => fundStore.records.filter((item) => item.type === 'income'))
const collectRecords = computed(() => fundStore.records.filter((item) => item.type === 'collect'))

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

function syncFromOnline() {
  collectForm.lastEdited = 'online'
  collectForm.online_amount = clampMoney(collectForm.online_amount)
  const total = Number(collectForm.attendees) * Number(collectForm.per_capita)
  const online = Number(collectForm.online_amount || 0)
  if (total > 0) {
    collectForm.offline_amount = Math.max(total - online, 0).toFixed(2)
  }
}

function syncFromOffline() {
  collectForm.lastEdited = 'offline'
  collectForm.offline_amount = clampMoney(collectForm.offline_amount)
  const total = Number(collectForm.attendees) * Number(collectForm.per_capita)
  const offline = Number(collectForm.offline_amount || 0)
  if (total > 0) {
    collectForm.online_amount = Math.max(total - offline, 0).toFixed(2)
  }
}

async function loadData() {
  actionError.value = ''
  loadingUsers.value = true
  try {
    await Promise.all([usersStore.fetchUsers(), fundStore.fetchBoard(true)])
  } catch (error) {
    actionError.value = parseApiError(error)
  } finally {
    loadingUsers.value = false
  }
}

async function changeRole(userId: number, role: 'admin' | 'user') {
  actionError.value = ''
  try {
    await usersApi.updateRole(userId, role)
    await usersStore.fetchUsers()
  } catch (error) {
    actionError.value = parseApiError(error)
  }
}

function resetIncomeForm() {
  incomeForm.id = 0
  incomeForm.date = today()
  incomeForm.amount = ''
  incomeForm.income_type = 'online'
}

function editIncome(item: (typeof incomeRecords.value)[number]) {
  incomeForm.id = item.id
  incomeForm.date = item.date
  incomeForm.amount = String(Number(item.amount).toFixed(2))
  incomeForm.income_type = item.income_type
}

async function submitIncome() {
  actionError.value = ''
  if (Number(incomeForm.amount) <= 0) {
    actionError.value = '收入金额必须大于 0'
    return
  }

  savingIncome.value = true
  try {
    const payload = {
      date: incomeForm.date,
      amount: Number(incomeForm.amount).toFixed(2),
      income_type: incomeForm.income_type,
    }

    if (incomeForm.id) {
      await fundsApi.updateIncome(incomeForm.id, payload)
    } else {
      await fundsApi.createIncome(payload)
    }
    resetIncomeForm()
    await fundStore.fetchBoard(true)
    await fundStore.refreshBalance()
  } catch (error) {
    actionError.value = parseApiError(error)
  } finally {
    savingIncome.value = false
  }
}

function resetCollectForm() {
  collectForm.id = 0
  collectForm.date = today()
  collectForm.attendees = '0'
  collectForm.per_capita = ''
  collectForm.online_amount = ''
  collectForm.offline_amount = ''
  collectForm.lastEdited = 'online'
}

function editCollect(item: (typeof collectRecords.value)[number]) {
  collectForm.id = item.id
  collectForm.date = item.date
  collectForm.attendees = String(item.attendees)
  collectForm.per_capita = String(Number(item.per_capita).toFixed(2))
  collectForm.online_amount = String(Number(item.online_amount).toFixed(2))
  collectForm.offline_amount = String(Number(item.offline_amount).toFixed(2))
}

async function submitCollect() {
  actionError.value = ''

  const attendees = Number(collectForm.attendees)
  const perCapita = Number(collectForm.per_capita)
  const online = Number(collectForm.online_amount)
  const offline = Number(collectForm.offline_amount)

  if (attendees <= 0 || perCapita <= 0) {
    actionError.value = '人数和人均金额必须大于 0'
    return
  }

  const total = attendees * perCapita
  if (Math.abs(online + offline - total) > 0.01) {
    actionError.value = '线上 + 线下 必须等于 人数 × 人均'
    return
  }

  savingCollect.value = true
  try {
    const payload = {
      date: collectForm.date,
      attendees,
      per_capita: perCapita.toFixed(2),
      online_amount: online.toFixed(2),
      offline_amount: offline.toFixed(2),
    }

    if (collectForm.id) {
      await fundsApi.updateCollect(collectForm.id, payload)
    } else {
      await fundsApi.createCollect(payload)
    }
    resetCollectForm()
    await fundStore.fetchBoard(true)
    await fundStore.refreshBalance()
  } catch (error) {
    actionError.value = parseApiError(error)
  } finally {
    savingCollect.value = false
  }
}

async function downloadReport() {
  actionError.value = ''
  exporting.value = true
  try {
    const blob = await exportApi.downloadExcel(dateRange.start, dateRange.end)
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `fund_report_${dateRange.start}_${dateRange.end}.xlsx`
    document.body.appendChild(a)
    a.click()
    a.remove()
    URL.revokeObjectURL(url)
  } catch (error) {
    actionError.value = parseApiError(error)
  } finally {
    exporting.value = false
  }
}

onMounted(() => {
  loadData()
})
</script>

<template>
  <div class="space-y-5">
    <section class="card-surface">
      <div class="flex flex-wrap items-center justify-between gap-3">
        <h1 class="text-xl font-semibold">Super 管理台</h1>
        <div class="rounded-xl bg-accent-50 px-3 py-1.5 text-sm text-accent-600">
          实时余额：{{ currency(fundStore.totalBalance) }}
        </div>
      </div>
      <p class="mt-2 text-sm text-slate-500">可管理用户角色、创建/修改收支、导出报表。</p>
      <p v-if="actionError" class="mt-3 text-sm text-rose-500">{{ actionError }}</p>
    </section>

    <section class="grid gap-5 lg:grid-cols-2">
      <div class="card-surface">
        <div class="mb-4 flex items-center justify-between">
          <h2 class="font-semibold">收入维护</h2>
          <button v-if="incomeForm.id" type="button" class="text-sm text-slate-500" @click="resetIncomeForm">取消编辑</button>
        </div>

        <div class="grid gap-3 sm:grid-cols-2">
          <label class="text-sm text-slate-600">
            日期
            <input v-model="incomeForm.date" type="date" class="mt-1 w-full rounded-xl border-slate-200" />
          </label>
          <label class="text-sm text-slate-600">
            收入类型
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

        <button
          type="button"
          class="mt-4 rounded-xl bg-accent-500 px-4 py-2 text-sm font-medium text-white hover:bg-accent-600 disabled:cursor-not-allowed disabled:opacity-60"
          :disabled="savingIncome"
          @click="submitIncome"
        >
          {{ savingIncome ? '保存中...' : incomeForm.id ? '保存修改' : '创建收入' }}
        </button>

        <div class="mt-4 space-y-2">
          <button
            v-for="item in incomeRecords"
            :key="item.id"
            type="button"
            class="flex w-full items-center justify-between rounded-xl border border-slate-200 px-3 py-2 text-left text-sm hover:border-accent-300"
            @click="editIncome(item)"
          >
            <span>{{ item.date }} · {{ item.income_type === 'online' ? '线上' : '线下' }}</span>
            <span class="font-medium text-accent-600">{{ currency(item.amount) }}</span>
          </button>
        </div>
      </div>

      <div class="card-surface">
        <div class="mb-4 flex items-center justify-between">
          <h2 class="font-semibold">收班费维护</h2>
          <button v-if="collectForm.id" type="button" class="text-sm text-slate-500" @click="resetCollectForm">取消编辑</button>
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
              @input="syncFromOnline"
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
              @input="syncFromOffline"
            />
          </label>
        </div>

        <button
          type="button"
          class="mt-4 rounded-xl bg-accent-500 px-4 py-2 text-sm font-medium text-white hover:bg-accent-600 disabled:cursor-not-allowed disabled:opacity-60"
          :disabled="savingCollect"
          @click="submitCollect"
        >
          {{ savingCollect ? '保存中...' : collectForm.id ? '保存修改' : '创建收班费' }}
        </button>

        <div class="mt-4 space-y-2">
          <button
            v-for="item in collectRecords"
            :key="item.id"
            type="button"
            class="flex w-full items-center justify-between rounded-xl border border-slate-200 px-3 py-2 text-left text-sm hover:border-accent-300"
            @click="editCollect(item)"
          >
            <span>{{ item.date }} · {{ item.attendees }} 人 × {{ item.per_capita }}</span>
            <span class="font-medium text-accent-600">{{ currency(item.amount) }}</span>
          </button>
        </div>
      </div>
    </section>

    <section class="card-surface">
      <h2 class="font-semibold">用户管理</h2>
      <p class="mt-1 text-sm text-slate-500">查看是否已改密，并通过下拉菜单修改 admin/user。</p>

      <div class="mt-4 overflow-x-auto">
        <table class="w-full min-w-[580px] border-collapse text-left text-sm">
          <thead>
            <tr class="border-b border-slate-200 text-slate-500">
              <th class="py-2">用户名</th>
              <th class="py-2">角色</th>
              <th class="py-2">密码状态</th>
              <th class="py-2">操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="user in usersStore.users" :key="user.id" class="border-b border-slate-100">
              <td class="py-2 font-medium text-slate-700">{{ user.username }}</td>
              <td class="py-2">{{ user.role }}</td>
              <td class="py-2">
                <span :class="user.pwd_changed ? 'text-emerald-600' : 'text-amber-600'">
                  {{ user.pwd_changed ? '已改密' : '未改密' }}
                </span>
              </td>
              <td class="py-2">
                <select
                  v-if="user.role !== 'super'"
                  class="rounded-lg border-slate-200 text-sm"
                  :value="user.role"
                  @change="changeRole(user.id, ($event.target as HTMLSelectElement).value as 'admin' | 'user')"
                >
                  <option value="admin">admin</option>
                  <option value="user">user</option>
                </select>
                <span v-else class="text-xs text-slate-400">super 不可变更</span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <p v-if="loadingUsers" class="mt-3 text-sm text-slate-500">加载中...</p>
    </section>

    <section class="card-surface">
      <h2 class="font-semibold">报表导出</h2>
      <div class="mt-3 grid gap-3 sm:grid-cols-3">
        <label class="text-sm text-slate-600">
          开始日期
          <input v-model="dateRange.start" type="date" class="mt-1 w-full rounded-xl border-slate-200" />
        </label>
        <label class="text-sm text-slate-600">
          结束日期
          <input v-model="dateRange.end" type="date" class="mt-1 w-full rounded-xl border-slate-200" />
        </label>
        <div class="flex items-end">
          <button
            type="button"
            class="w-full rounded-xl bg-slate-900 px-4 py-2 text-sm font-medium text-white hover:bg-slate-800 disabled:cursor-not-allowed disabled:opacity-60"
            :disabled="exporting"
            @click="downloadReport"
          >
            {{ exporting ? '导出中...' : '导出为 Excel' }}
          </button>
        </div>
      </div>
    </section>
  </div>
</template>
