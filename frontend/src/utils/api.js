import axios from 'axios'
import toast from 'react-hot-toast'
import { authUtils } from './auth'

const API_BASE_URL = '/api/v1'

// Создаем экземпляр axios с базовой конфигурацией
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})


// Интерцептор для добавления токена авторизации
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Интерцептор для обработки ответов
api.interceptors.response.use(
  (response) => {
    return response
  },
  (error) => {
    if (error.response?.status === 401) {
      // Токен истек или недействителен
      localStorage.removeItem('access_token')
      localStorage.removeItem('refresh_token')
      window.location.href = '/login'
    } else if (error.response?.status >= 500) {
      toast.error('Ошибка сервера. Попробуйте позже.')
    } else if (error.response?.data?.detail) {
      toast.error(error.response.data.detail)
    } else {
      toast.error('Произошла ошибка')
    }
    return Promise.reject(error)
  }
)

// API методы для аутентификации
export const authAPI = {
  register: (userData) => api.post('/auth/register', userData),
  login: (formData) => api.post('/auth/login', formData, {
    headers: {
      'Content-Type': 'application/x-www-form-urlencoded',
    },
  }),
  getMe: () => api.get('/auth/me'),
  vkLogin: () => api.get('/auth/vk'),
  yandexLogin: () => api.get('/auth/yandex'),
}

// API методы для категорий
export const categoriesAPI = {
  getCategories: () => api.get('/categories'),
  getCategory: (id) => api.get(`/categories/${id}`),
}

// API методы для товаров
export const productsAPI = {
  getProducts: (filters) => api.post('/products', filters),
  getProduct: (id) => api.get(`/products/${id}`),
  getRecommendations: (id, limit = 5, strategy = 'hybrid') => 
    api.get(`/products/${id}/recommendations?limit=${limit}&strategy=${strategy}`),
}

// API методы для корзины
export const cartAPI = {
  getCart: () => api.get('/cart'),
  addToCart: (item) => api.post('/cart', item),
  updateCartItem: (productId, update) => api.put(`/cart/${productId}`, update),
  removeFromCart: (productId) => api.delete(`/cart/${productId}`),
  clearCart: () => api.delete('/cart'),
}

// API методы для заказов
export const ordersAPI = {
  createOrder: (orderData) => api.post('/orders', orderData),
  getOrders: () => api.get('/orders'),
  getOrder: (id) => api.get(`/orders/${id}`),
}

// API методы для интеграций
export const integrationsAPI = {
  suggestAddress: (query) => api.get(`/integrations/address/suggest?query=${encodeURIComponent(query)}`),
  askAssistant: (query) => api.post('/integrations/assistant', query), // ИЗМЕНЕНО
  generateDescription: (productData) => api.post('/integrations/generate-description', productData),
}

export default api