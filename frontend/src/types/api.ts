export type Role = 'super' | 'admin' | 'user'

export interface UserPublic {
  id: number
  username: string
  role: Role
  pwd_changed: number
  force_reset_pwd: boolean
}

export interface ApiEnvelope<T> {
  code: number
  msg: string
  data: T
}

export interface LoginResponse {
  user: UserPublic
  token: string
}

export type ExpenseStatus = 0 | 1 | 2

interface BaseRecord {
  id: number
  date: string
  amount: number
  summary: string
}

export interface CollectRecord extends BaseRecord {
  type: 'collect'
  status: null
  attendees: number
  per_capita: number
  online_amount: number
  offline_amount: number
}

export interface IncomeRecord extends BaseRecord {
  type: 'income'
  status: null
  income_type: 'online' | 'offline'
}

export interface ExpenseRecord extends BaseRecord {
  type: 'expense'
  status: ExpenseStatus
  content: string
  payer: string
  remark: string
  proofs: string[]
}

export type BoardRecord = CollectRecord | IncomeRecord | ExpenseRecord

export interface BoardPayload {
  total_balance: number
  list: BoardRecord[]
  total_pages: number
}

export interface RecordsPayload {
  list: BoardRecord[]
  total_pages: number
}

export interface UserListItem {
  id: number
  username: string
  role: Role
  pwd_changed: number
}

export interface UploadQueueItem {
  id: string
  file: File
  previewUrl: string
  status: 'idle' | 'uploading' | 'error'
  error?: string
}

export interface ExpenseFormInput {
  date: string
  payer: string
  content: string
  amount: string
  remark: string
}

export interface ExpenseSubmitPayload {
  fields: ExpenseFormInput
  retainProofs: string[]
  newProofFiles: File[]
}

export interface IncomePayload {
  date: string
  amount: string
  income_type: 'online' | 'offline'
}

export interface CollectPayload {
  date: string
  attendees: number
  per_capita: string
  online_amount: string
  offline_amount: string
}
