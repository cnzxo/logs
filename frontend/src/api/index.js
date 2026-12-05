import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
})

export function search(params) {
  return api.get('/search', { params })
}

export function getStats() {
  return api.get('/admin/stats')
}

export function startImport() {
  return api.post('/admin/import')
}

export function getImportLogs(params) {
  return api.get('/admin/import-logs', { params })
}

export function getImportLogDetail(id) {
  return api.get(`/admin/import-logs/${id}`)
}