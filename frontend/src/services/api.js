import axios from 'axios'

const API_BASE_URL = '/api'

// Create axios instance
const api = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        'Content-Type': 'application/json',
    },
})

// Add auth token to requests
api.interceptors.request.use((config) => {
    const token = localStorage.getItem('token')
    if (token) {
        config.headers.Authorization = `Bearer ${token}`
    }
    return config
})

// Auth API
export const authAPI = {
    register: (email, password) => api.post('/auth/register', { email, password }),
    login: (email, password) => api.post('/auth/login', { email, password }),
    getMe: () => api.get('/auth/me'),
}

// Topics API
export const topicsAPI = {
    getAll: () => api.get('/topics'),
    create: (data) => api.post('/topics', data),
    get: (id) => api.get(`/topics/${id}`),
    update: (id, data) => api.put(`/topics/${id}`, data),
    delete: (id) => api.delete(`/topics/${id}`),

    // Preferences
    createPreferences: (data) => api.post('/topics/onboarding/preferences', data),
    getPreferences: () => api.get('/topics/onboarding/preferences'),
}

// Documents API
export const documentsAPI = {
    upload: (topicId, file) => {
        const formData = new FormData()
        formData.append('file', file)
        return api.post(`/documents/topics/${topicId}/upload`, formData, {
            headers: { 'Content-Type': 'multipart/form-data' },
        })
    },
    getAll: (topicId) => api.get(`/documents/topics/${topicId}/documents`),
    delete: (id) => api.delete(`/documents/${id}`),
}

// Chat API
export const chatAPI = {
    query: (data) => api.post('/chat/query', data),
    getConversations: () => api.get('/chat/conversations'),
    getConversation: (id) => api.get(`/chat/conversations/${id}`),
}

// Learning API
export const learningAPI = {
    generateQuiz: (data) => api.post('/learning/generate-quiz', data),
    submitQuiz: (data) => api.post('/learning/submit-quiz', data),
    getVideos: (topicName) => api.get('/learning/videos', { params: { topic_name: topicName } }),
    getNextTopic: () => api.get('/learning/next-topic'),
}

// Analytics API
export const analyticsAPI = {
    getOverview: () => api.get('/analytics/overview'),
    getTopicAnalytics: (topicId) => api.get(`/analytics/topic/${topicId}`),
}

export default api
