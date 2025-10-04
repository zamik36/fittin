import React, { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Search, ShoppingCart, User, Menu, X, LogOut } from 'lucide-react'
import { authUtils } from '../../utils/auth'
import { useQuery } from 'react-query'
import toast from 'react-hot-toast'
import { authAPI, cartAPI } from '../../utils/api' 

const Header = () => {
  const [isMenuOpen, setIsMenuOpen] = useState(false)
  const [isUserMenuOpen, setIsUserMenuOpen] = useState(false)
  const navigate = useNavigate()

  const isAuthenticated = authUtils.isAuthenticated()

  const { data: user } = useQuery(
    'currentUser',
    () => authAPI.getMe().then(res => res.data),
    {
      enabled: authUtils.isAuthenticated(),
      retry: false,
    }
  )

  const { data: cartData } = useQuery(
    'cart',
    () => cartAPI.getCart().then(res => res.data),
    {
      enabled: isAuthenticated, // И здесь тоже
    }
  )

  const handleLogout = () => {
    authUtils.logout()
    toast.success('Вы вышли из системы')
    setIsUserMenuOpen(false)
    navigate('/')
  }

  const handleOAuthLogin = async (provider) => {
    try {
      const response = await authAPI[`${provider}Login`]()
      window.location.href = response.data.authorization_url
    } catch (error) {
      toast.error('Ошибка авторизации')
    }
  }

  return (
    <header className="bg-white shadow-soft sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center h-16">
          {/* Логотип */}
          <Link to="/" className="flex items-center space-x-2">
            <div className="w-8 h-8 bg-gradient-to-br from-primary-500 to-primary-700 rounded-lg flex items-center justify-center">
              <span className="text-white font-bold text-lg">М</span>
            </div>
            <span className="text-xl font-serif font-semibold text-gray-900">
              Меха и шубы
            </span>
          </Link>

          {/* Навигация для десктопа */}
          <nav className="hidden md:flex items-center space-x-8">
            <Link to="/catalog" className="text-gray-700 hover:text-primary-600 transition-colors">
              Каталог
            </Link>
            <Link to="/about" className="text-gray-700 hover:text-primary-600 transition-colors">
              О нас
            </Link>
            <Link to="/contact" className="text-gray-700 hover:text-primary-600 transition-colors">
              Контакты
            </Link>
          </nav>

          {/* Поиск */}
          <div className="hidden md:flex items-center flex-1 max-w-md mx-8">
            <div className="relative w-full">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-4 h-4" />
              <input
                type="text"
                placeholder="Поиск товаров..."
                className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                onKeyPress={(e) => {
                  if (e.key === 'Enter') {
                    navigate(`/catalog?search=${e.target.value}`)
                  }
                }}
              />
            </div>
          </div>

          {/* Действия пользователя */}
          <div className="flex items-center space-x-4">
            {/* Корзина */}
            <Link to="/cart" className="relative p-2 text-gray-700 hover:text-primary-600 transition-colors">
              <ShoppingCart className="w-6 h-6" />
              {isAuthenticated && (
                <span className="absolute -top-1 -right-1 bg-primary-600 text-white text-xs rounded-full w-5 h-5 flex items-center justify-center">
                  {cartData?.items_count || 0} {/* ДИНАМИЧЕСКИЙ СЧЕТЧИК */}
                </span>
              )}
            </Link>

            {/* Пользователь */}
            {authUtils.isAuthenticated() ? (
              <div className="relative">
                <button
                  onClick={() => setIsUserMenuOpen(!isUserMenuOpen)}
                  className="flex items-center space-x-2 p-2 text-gray-700 hover:text-primary-600 transition-colors"
                >
                  <User className="w-6 h-6" />
                  <span className="hidden sm:block">{user?.first_name || 'Пользователь'}</span>
                </button>

                {isUserMenuOpen && (
                  <div className="absolute right-0 mt-2 w-48 bg-white rounded-lg shadow-medium border border-gray-200 py-2">
                    <Link
                      to="/profile"
                      className="block px-4 py-2 text-sm text-gray-700 hover:bg-gray-50"
                      onClick={() => setIsUserMenuOpen(false)}
                    >
                      Профиль
                    </Link>
                    <Link
                      to="/orders"
                      className="block px-4 py-2 text-sm text-gray-700 hover:bg-gray-50"
                      onClick={() => setIsUserMenuOpen(false)}
                    >
                      Заказы
                    </Link>
                    <button
                      onClick={handleLogout}
                      className="block w-full text-left px-4 py-2 text-sm text-red-600 hover:bg-gray-50 flex items-center space-x-2"
                    >
                      <LogOut className="w-4 h-4" />
                      <span>Выйти</span>
                    </button>
                  </div>
                )}
              </div>
            ) : (
              <div className="flex items-center space-x-2">
                <Link to="/login" className="btn-outline">
                  Войти
                </Link>
                <Link to="/register" className="btn-primary">
                  Регистрация
                </Link>
              </div>
            )}

            {/* Мобильное меню */}
            <button
              onClick={() => setIsMenuOpen(!isMenuOpen)}
              className="md:hidden p-2 text-gray-700 hover:text-primary-600 transition-colors"
            >
              {isMenuOpen ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
            </button>
          </div>
        </div>

        {/* Мобильное меню */}
        {isMenuOpen && (
          <div className="md:hidden border-t border-gray-200 py-4">
            <nav className="flex flex-col space-y-4">
              <Link
                to="/catalog"
                className="text-gray-700 hover:text-primary-600 transition-colors"
                onClick={() => setIsMenuOpen(false)}
              >
                Каталог
              </Link>
              <Link
                to="/about"
                className="text-gray-700 hover:text-primary-600 transition-colors"
                onClick={() => setIsMenuOpen(false)}
              >
                О нас
              </Link>
              <Link
                to="/contact"
                className="text-gray-700 hover:text-primary-600 transition-colors"
                onClick={() => setIsMenuOpen(false)}
              >
                Контакты
              </Link>
              
              {/* Мобильный поиск */}
              <div className="pt-4 border-t border-gray-200">
                <div className="relative">
                  <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-4 h-4" />
                  <input
                    type="text"
                    placeholder="Поиск товаров..."
                    className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                    onKeyPress={(e) => {
                      if (e.key === 'Enter') {
                        navigate(`/catalog?search=${e.target.value}`)
                        setIsMenuOpen(false)
                      }
                    }}
                  />
                </div>
              </div>

              {/* Мобильная авторизация */}
              {!authUtils.isAuthenticated() && (
                <div className="pt-4 border-t border-gray-200 flex flex-col space-y-2">
                  <button
                    onClick={() => handleOAuthLogin('vk')}
                    className="w-full bg-blue-600 text-white py-2 px-4 rounded-lg hover:bg-blue-700 transition-colors"
                  >
                    Войти через VK
                  </button>
                  <button
                    onClick={() => handleOAuthLogin('yandex')}
                    className="w-full bg-yellow-500 text-white py-2 px-4 rounded-lg hover:bg-yellow-600 transition-colors"
                  >
                    Войти через Яндекс
                  </button>
                </div>
              )}
            </nav>
          </div>
        )}
      </div>
    </header>
  )
}

export default Header