import axios from 'axios'
import { ElMessage } from 'element-plus'

import { clearAuth, getToken } from './storage'
import router from '../router'

const request = axios.create({
  baseURL: '/api',
  timeout: 15000
})

request.interceptors.request.use((config) => {
  const token = getToken()
  if (token) {
    config.headers.Authorization = 'Bearer ' + token
  }
  return config
})

request.interceptors.response.use(
  (response) => {
    if (response.config.responseType === 'blob') {
      return response
    }
    const res = response.data
    if (res.code === 0) {
      return res
    }
    ElMessage.error(res.message || '请求失败')
    return Promise.reject(new Error(res.message || '请求失败'))
  },
  (error) => {
    const res = error.response && error.response.data
    if (res && (res.code === 401 || error.response.status === 401)) {
      clearAuth()
      ElMessage.error('登录已过期，请重新登录')
      router.push('/login')
    } else {
      ElMessage.error((res && res.message) || error.message || '网络错误')
    }
    return Promise.reject(error)
  }
)

export default request
