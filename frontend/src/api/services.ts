import { http, unwrap } from '@/api/http'
import type {
  BoardPayload,
  CollectPayload,
  ExpenseRecord,
  ExpenseStatus,
  IncomePayload,
  LoginResponse,
  RecordsPayload,
  UserListItem,
  UserPublic,
} from '@/types/api'

export const authApi = {
  login(username: string, password: string) {
    return http.post('/auth/login', { username, password }).then(unwrap<LoginResponse>)
  },
  me() {
    return http.get('/auth/me').then(unwrap<UserPublic>)
  },
  changePassword(old_password: string, new_password: string) {
    return http
      .post('/auth/change-password', { old_password, new_password })
      .then(unwrap<UserPublic>)
  },
  logout() {
    return http.post('/auth/logout').then(unwrap<Record<string, never>>)
  },
}

export const fundsApi = {
  board(page = 1, size = 20) {
    return http.get('/funds/board', { params: { page, size } }).then(unwrap<BoardPayload>)
  },
  records(page = 1, size = 20) {
    return http.get('/funds/records', { params: { page, size } }).then(unwrap<RecordsPayload>)
  },
  createExpense(form: FormData) {
    return http.post('/funds/expense', form).then(unwrap<ExpenseRecord>)
  },
  updateExpense(id: number, form: FormData) {
    return http.put(`/funds/expense/${id}`, form).then(unwrap<ExpenseRecord>)
  },
  updateExpenseStatus(id: number, status: ExpenseStatus) {
    return http.patch(`/funds/expense/${id}/status`, { status }).then(unwrap<ExpenseRecord>)
  },
  createIncome(payload: IncomePayload) {
    return http.post('/funds/income', payload).then(unwrap)
  },
  updateIncome(id: number, payload: IncomePayload) {
    return http.put(`/funds/income/${id}`, payload).then(unwrap)
  },
  createCollect(payload: CollectPayload) {
    return http.post('/funds/collect', payload).then(unwrap)
  },
  updateCollect(id: number, payload: CollectPayload) {
    return http.put(`/funds/collect/${id}`, payload).then(unwrap)
  },
  deleteRecord(type: 'collect' | 'income' | 'expense', id: number) {
    return http.delete(`/funds/record/${type}/${id}`).then(unwrap)
  },
}

export const usersApi = {
  list() {
    return http.get('/users').then(unwrap<UserListItem[]>)
  },
  updateRole(id: number, role: 'admin' | 'user') {
    return http.put(`/users/${id}/role`, { role }).then(unwrap<UserListItem>)
  },
}

export const exportApi = {
  async downloadExcel(start_date: string, end_date: string) {
    const response = await http.get('/export/excel', {
      params: { start_date, end_date },
      responseType: 'blob',
    })
    return response.data as Blob
  },
}
