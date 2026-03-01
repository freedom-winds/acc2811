<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import ExpenseForm from '@/components/forms/ExpenseForm.vue'
import { fundsApi } from '@/api/services'
import { useFundStore } from '@/stores/fund'
import type { ExpenseSubmitPayload } from '@/types/api'
import { parseApiError } from '@/utils/format'

const router = useRouter()
const fundStore = useFundStore()

const submitting = ref(false)
const serverError = ref('')

async function handleSubmit(payload: ExpenseSubmitPayload) {
  serverError.value = ''
  submitting.value = true

  const form = new FormData()
  form.append('date', payload.fields.date)
  form.append('payer', payload.fields.payer)
  form.append('content', payload.fields.content)
  form.append('amount', payload.fields.amount)
  form.append('remark', payload.fields.remark)
  for (const file of payload.newProofFiles) {
    form.append('proofs', file)
  }

  try {
    await fundsApi.createExpense(form)
    await fundStore.fetchBoard(true)
    await fundStore.refreshBalance()
    await router.push({ name: 'board' })
  } catch (error) {
    serverError.value = parseApiError(error)
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <div class="mx-auto w-full max-w-3xl">
    <ExpenseForm
      title="提交班费报销"
      submit-text="提交报销"
      :submitting="submitting"
      :server-error="serverError"
      @submit="handleSubmit"
      @cancel="router.push({ name: 'board' })"
    />
  </div>
</template>
