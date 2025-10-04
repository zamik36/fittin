import { authAPI } from './api'

export const authUtils = {
  // Проверка авторизации
  isAuthenticated: () => {
    return !!localStorage.getItem('access_token')
  },

  // Получение токена
  getToken: () => {
    return localStorage.getItem('access_token')
  },

  // Сохранение токенов
  setTokens: (accessToken, refreshToken) => {
    localStorage.setItem('access_token', accessToken)
    if (refreshToken) {
      localStorage.setItem('refresh_token', refreshToken)
    }
  },

  // Очистка токенов
  clearTokens: () => {
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
  },

  // Выход из системы
  logout: () => {
    authUtils.clearTokens()
    window.location.href = '/'
  },

  // Получение информации о пользователе
  getCurrentUser: async () => {
    try {
      const response = await authAPI.getMe()
      return response.data
    } catch (error) {
      authUtils.logout()
      return null
    }
  },

  // Форматирование ошибок валидации
  formatValidationErrors: (error) => {
    if (error.response?.data?.detail) {
      if (Array.isArray(error.response.data.detail)) {
        return error.response.data.detail.map(err => err.msg).join(', ')
      }
      return error.response.data.detail
    }
    return 'Произошла ошибка'
  }
}