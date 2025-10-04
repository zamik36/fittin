import React from 'react'
import { Routes, Route } from 'react-router-dom'
import { authUtils } from './utils/auth'

// Pages
import HomePage from './pages/HomePage'
import CatalogPage from './pages/CatalogPage'
import LoginPage from './pages/LoginPage'
import RegisterPage from './pages/RegisterPage'
import ProductDetailPage from './pages/ProductDetailPage' // Импорт страницы товара
import CartPage from './pages/CartPage' // Импорт страницы корзины
import CheckoutPage from './pages/CheckoutPage';
import OAuthCallback from './pages/OAuthCallback';
import OrderSuccessPage from './pages/OrderSuccessPage'; // Импорт страницы успеха
import OrdersPage from './pages/OrdersPage';


// Protected Route Component
const ProtectedRoute = ({ children }) => {
  if (!authUtils.isAuthenticated()) {
    window.location.href = '/login'
    return null
  }
  return children
}

function App() {
  return (
    <div className="App">
      <Routes>
        {/* Public Routes */}
        <Route path="/" element={<HomePage />} />
        <Route path="/catalog" element={<CatalogPage />} />
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />
        <Route path="/product/:id" element={<ProductDetailPage />} />
        <Route path="/auth/callback" element={<OAuthCallback />} />
         <Route path="/order-success" element={<OrderSuccessPage />} />
        
        {/* Protected Routes */}
        <Route 
          path="/cart" 
          element={
            <ProtectedRoute>
              <CartPage />
            </ProtectedRoute>
          } 
        />

        <Route 
          path="/checkout" 
          element={
            <ProtectedRoute>
              <CheckoutPage />
            </ProtectedRoute>
          } 
        />
        
        <Route 
          path="/orders" 
          element={
            <ProtectedRoute>
              <OrdersPage />
            </ProtectedRoute>
          } 
        />
        
        <Route 
          path="/profile" 
          element={
            <ProtectedRoute>
              <div className="min-h-screen bg-gray-50 py-8">
                <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
                  <h1 className="text-3xl font-serif font-bold text-gray-900 mb-8">
                    Профиль
                  </h1>
                  <div className="bg-white rounded-lg shadow-soft p-8 text-center">
                    <div className="text-6xl mb-4">👤</div>
                    <h2 className="text-xl font-semibold text-gray-900 mb-2">
                      Профиль пользователя
                    </h2>
                    <p className="text-gray-600 mb-6">
                      Здесь будет информация о профиле пользователя
                    </p>
                    <button 
                      onClick={() => authUtils.logout()}
                      className="btn-danger"
                    >
                      Выйти из аккаунта
                    </button>
                  </div>
                </div>
              </div>
            </ProtectedRoute>
          } 
        />
        
        {/* Product Detail Page */}
        <Route 
          path="/product/:id" 
          element={
            <div className="min-h-screen bg-gray-50 py-8">
              <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
                <h1 className="text-3xl font-serif font-bold text-gray-900 mb-8">
                  Страница товара
                </h1>
                <div className="bg-white rounded-lg shadow-soft p-8 text-center">
                  <div className="text-6xl mb-4">🦊</div>
                  <h2 className="text-xl font-semibold text-gray-900 mb-2">
                  Детальная страница товара
                  </h2>
                  <p className="text-gray-600 mb-6">
                    Здесь будет подробная информация о товаре
                  </p>
                  <a href="/catalog" className="btn-primary">
                    Вернуться в каталог
                  </a>
                </div>
              </div>
            </div>
          } 
        />
        
        {/* 404 Page */}
        <Route 
          path="*" 
          element={
            <div className="min-h-screen bg-gray-50 flex items-center justify-center">
              <div className="text-center">
                <div className="text-6xl mb-4">404</div>
                <h1 className="text-3xl font-serif font-bold text-gray-900 mb-4">
                  Страница не найдена
                </h1>
                <p className="text-gray-600 mb-8">
                  Запрашиваемая страница не существует
                </p>
                <a href="/" className="btn-primary">
                  На главную
                </a>
              </div>
            </div>
          } 
        />
      </Routes>
    </div>
  )
}

export default App