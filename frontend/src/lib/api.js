import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000',
  timeout: 20000,
})

export async function fetchPapers() {
  const response = await api.get('/papers/')
  return response.data
}

export async function fetchAnalytics() {
  const response = await api.get('/analytics/')
  return response.data
}

export async function fetchPaper(paperId) {
  const response = await api.get(`/papers/${paperId}`)
  return response.data
}

export async function uploadPaper(file) {
  const formData = new FormData()
  formData.append('file', file)
  const response = await api.post('/upload/', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  })
  return response.data
}

export async function comparePapers(paperId1, paperId2, query = 'Compare the papers') {
  const response = await api.post('/compare/', { paper_id_1: paperId1, paper_id_2: paperId2, query })
  return response.data
}

export async function researchGapAnalysis(paperIds, query = 'Identify research gaps and future directions') {
  const response = await api.post('/research-gap/', { paper_ids: paperIds, query })
  return response.data
}

export async function chatWithPapers(message, paperId = null, topK = 5, sessionId = null) {
  const response = await api.post('/chat/', { message, paper_id: paperId, top_k: topK, session_id: sessionId })
  return response.data
}

export async function summarizePaper(paperId, payload) {
  const response = await api.post(`/summarize/${paperId}`, payload)
  return response.data
}

export default api
