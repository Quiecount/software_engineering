export const CATEGORY_MAP = {
  water: { label: '水电维修', icon: '🚰', color: '#2f6bff' },
  electric: { label: '水电维修', icon: '💡', color: '#f59e0b' },
  furniture: { label: '家具损坏', icon: '🪑', color: '#10b981' },
  door: { label: '门窗问题', icon: '🚪', color: '#8b5cf6' },
  network: { label: '网络故障', icon: '📶', color: '#06b6d4' },
  other: { label: '其他', icon: '🔧', color: '#909399' }
}

export const STATUS_MAP = {
  submitted: { label: '待派单', type: 'info' },
  assigned: { label: '待接单', type: 'warning' },
  repairing: { label: '维修中', type: 'primary' },
  completed: { label: '已完成', type: 'success' },
  rated: { label: '已评价', type: 'success' }
}

export const STATUS_STEPS = ['submitted', 'assigned', 'repairing', 'completed', 'rated']

export const PROGRESS_LABEL = {
  submitted: '已提交',
  assigned: '已派单',
  repairing: '维修中',
  completed: '已完成',
  rated: '已评价',
  rejected: '拒单退回'
}

export function categoryLabel(key) {
  return (CATEGORY_MAP[key] && CATEGORY_MAP[key].label) || key
}

export function statusLabel(key) {
  return (STATUS_MAP[key] && STATUS_MAP[key].label) || key
}

export function statusType(key) {
  return (STATUS_MAP[key] && STATUS_MAP[key].type) || 'info'
}

export function formatDateTime(value) {
  return value || '-'
}

export function formatDateLocal(value = new Date()) {
  const d = value instanceof Date ? value : new Date(value)
  const y = d.getFullYear()
  const m = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  return `${y}-${m}-${day}`
}
