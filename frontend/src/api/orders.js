import request from '../utils/request'

export function createOrder(data) {
  return request.post('/orders', data)
}

export function listOrders(params) {
  return request.get('/orders', { params })
}

export function getOrder(id) {
  return request.get(`/orders/${id}`)
}

export function assignOrder(id, workerId) {
  return request.put(`/orders/${id}/assign`, { worker_id: workerId })
}

export function reassignOrder(id, workerId) {
  return request.put(`/orders/${id}/reassign`, { worker_id: workerId })
}

export function acceptOrder(id, data) {
  return request.put(`/orders/${id}/accept`, data)
}

export function grabOrder(id, data) {
  return request.put(`/orders/${id}/grab`, data || {})
}

export function rejectOrder(id, reason) {
  return request.put(`/orders/${id}/reject`, { reason })
}

export function updateProgress(id, remark) {
  return request.put(`/orders/${id}/progress`, { remark })
}

export function completeOrder(id, data) {
  return request.put(`/orders/${id}/complete`, data)
}

export function rateOrder(id, data) {
  return request.post(`/orders/${id}/rate`, data)
}

export function uploadImages(id, files, type) {
  const form = new FormData()
  form.append('type', type)
  files.forEach((f) => form.append('files', f))
  return request.post(`/orders/${id}/images`, form, {
    headers: { 'Content-Type': 'multipart/form-data' }
  })
}

export function workerStats() {
  return request.get('/orders/worker/stats')
}

export function getSchedule(month) {
  return request.get('/orders/schedule', { params: month ? { month } : {} })
}

export function studentStats() {
  return request.get('/orders/student/stats')
}
