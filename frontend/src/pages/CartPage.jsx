import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useQuery, useQueryClient } from 'react-query'
import { Loader, ShoppingCart } from 'lucide-react'
import { cartAPI, ordersAPI } from '../utils/api';
import Layout from '../components/Layout/Layout'
import CartItem from '../components/Cart/CartItem'
import { formatPrice } from '../utils/format'
import toast from 'react-hot-toast'; 

const CartPage = () => {
  const queryClient = useQueryClient()
  const navigate = useNavigate();
  const [isProcessing, setIsProcessing] = useState(false);

  const { data: cartData, isLoading, isError } = useQuery('cart', () =>
    cartAPI.getCart().then((res) => res.data)
  )

  const handleUpdate = () => {
    queryClient.invalidateQueries('cart')
  }

  const handleRemove = () => {
    queryClient.invalidateQueries('cart')
  }
  
  const handleClearCart = async () => {
    try {
      await cartAPI.clearCart();
      toast.success("Корзина очищена");
      queryClient.invalidateQueries('cart');
    } catch (error) {
      toast.error("Не удалось очистить корзину");
    }
  }


  const renderContent = () => {
    if (isLoading) {
      return (
        <div className="flex justify-center items-center py-20">
          <Loader className="w-8 h-8 animate-spin text-primary-600" />
          <span className="ml-4 text-lg">Загрузка корзины...</span>
        </div>
      )
    }

    if (isError) {
      return (
        <div className="text-center py-20 text-red-500">
          Ошибка при загрузке корзины. Попробуйте обновить страницу.
        </div>
      )
    }

    if (!cartData || cartData.items.length === 0) {
      return (
        <div className="bg-white rounded-lg shadow-soft p-8 text-center">
          <div className="text-6xl mb-4">
            <ShoppingCart className="inline-block w-16 h-16 text-gray-300" />
          </div>
          <h2 className="text-xl font-semibold text-gray-900 mb-2">
            Ваша корзина пуста
          </h2>
          <p className="text-gray-600 mb-6">
            Добавьте товары, чтобы увидеть их здесь.
          </p>
          <Link to="/catalog" className="btn-primary">
            Перейти в каталог
          </Link>
        </div>
      )
    }

    return (
      <div className="flex flex-col lg:flex-row gap-8">
        {/* Cart Items */}
        <div className="lg:w-2/3 space-y-4">
          {cartData.items.map((item) => (
            <CartItem
              key={item.product_id}
              item={item}
              onUpdate={handleUpdate}
              onRemove={handleRemove}
            />
          ))}
        </div>

        {/* Cart Summary */}
        <div className="lg:w-1/3">
          <div className="bg-white rounded-lg shadow-soft p-6 sticky top-24">
            <h2 className="text-2xl font-serif font-bold mb-6">Сводка по заказу</h2>
            <div className="space-y-4">
              <div className="flex justify-between">
                <span className="text-gray-600">Товаров ({cartData.items_count} шт.):</span>
                <span className="font-medium">{formatPrice(cartData.total)}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Доставка:</span>
                <span className="font-medium">Бесплатно</span>
              </div>
              <div className="border-t border-gray-200 my-4"></div>
              <div className="flex justify-between text-xl font-bold">
                <span>Итого:</span>
                <span>{formatPrice(cartData.total)}</span>
              </div>
            </div>
            <Link to="/checkout" className="btn-primary w-full mt-6 py-3 text-base text-center">
              Перейти к оформлению
            </Link>
            <button
                onClick={handleClearCart}
                className="w-full text-center text-sm text-gray-500 hover:text-red-600 mt-4"
              >
                Очистить корзину
            </button>
          </div>
        </div>
      </div>
    )
  }

  return (
    <Layout>
      <div className="min-h-screen bg-gray-50 py-8">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <h1 className="text-3xl font-serif font-bold text-gray-900 mb-8">
            Корзина
          </h1>
          {renderContent()}
        </div>
      </div>
    </Layout>
  )
}

export default CartPage