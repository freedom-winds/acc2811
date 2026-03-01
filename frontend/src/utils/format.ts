import dayjs from 'dayjs'

export function currency(value: number | string): string {
  const numeric = Number(value || 0)
  return new Intl.NumberFormat('zh-CN', {
    style: 'currency',
    currency: 'CNY',
    minimumFractionDigits: 2,
  }).format(Number.isFinite(numeric) ? numeric : 0)
}

export function toDateLabel(date: string): string {
  return dayjs(date).format('YYYY年MM月DD日')
}

export function today(): string {
  return dayjs().format('YYYY-MM-DD')
}

export function toProofName(path: string): string {
  const parts = path.split('/')
  return parts[parts.length - 1] || path
}

export function apiAsset(path: string): string {
  if (path.startsWith('http://') || path.startsWith('https://')) {
    return path
  }
  if (!path.startsWith('/')) {
    return `/${path}`
  }
  return path
}

export function clampMoney(value: string): string {
  const normalized = value.replace(/[^\d.]/g, '')
  const pieces = normalized.split('.')
  if (pieces.length <= 1) {
    return pieces[0] || ''
  }
  return `${pieces[0]}.${(pieces[1] || '').slice(0, 2)}`
}

export function parseApiError(error: unknown): string {
  if (typeof error === 'string') {
    return error
  }

  if (error && typeof error === 'object' && 'response' in error) {
    const response = (error as { response?: { data?: { msg?: string } } }).response
    if (response?.data?.msg) {
      return response.data.msg
    }
  }

  return '请求失败，请稍后重试'
}
