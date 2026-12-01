import request from '../utils/request'

export function listUsers(params) {
  return request.get('/admin/users', { params })
}

export function toggleUserStatus(id, status) {
  return request.put(`/admin/users/${id}/status`, { status })
}

export function updateUser(id, data) {
  return request.put(`/admin/users/${id}`, data)
}

export function listWorkers() {
  return request.get('/admin/workers')
}

export function overview() {
  return request.get('/admin/overview')
}

export function statsCategory() {
  return request.get('/admin/statistics/category')
}

export function statsDaily(days) {
  return request.get('/admin/statistics/daily', { params: { days } })
}

export function statsBuilding() {
  return request.get('/admin/statistics/building')
}

export function statsEfficiency() {
  return request.get('/admin/statistics/efficiency')
}

export function exportUrl() {
  return '/api/admin/statistics/export'
}

export function getConfig() {
  return request.get('/admin/config')
}

export function updateConfig(data) {
  return request.put('/admin/config', data)
}

export function batchAutoDispatch() {
  return request.post('/admin/auto-dispatch')
}
