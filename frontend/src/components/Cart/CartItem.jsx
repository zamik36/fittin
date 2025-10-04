import React, { useState } from 'react'
import { Link } from 'react-router-dom'
import { Minus, Plus, Trash2, Heart } from 'lucide-react'
import { formatPrice } from '../../utils/format'
import { cartAPI } from '../../utils/api'
import toast from 'react-hot-toast'

const CartItem = ({ item, onUpdate, onRemove }) => {
  const [isUpdating, setIsUpdating] = useState(false)

  const handleQuantityChange = async (newQuantity) => {
    // Не даем уйти в 0 или меньше, для этого есть кнопка удаления
    if (newQuantity < 1) {
      handleRemove();
      return;
    }
    
    setIsUpdating(true)
    const toastId = toast.loading('Обновление...');
    try {
      await cartAPI.updateCartItem(item.product_id, { quantity: newQuantity })
      onUpdate() // Вызываем колбэк для инвалидации кэша
      toast.success('Количество обновлено', { id: toastId })
    } catch (error) {
      toast.error('Ошибка при обновлении', { id: toastId })
    } finally {
      setIsUpdating(false)
    }
  }

  const handleRemove = async () => {
    setIsUpdating(true)
    const toastId = toast.loading('Удаление...');
    try {
      await cartAPI.removeFromCart(item.product_id)
      onRemove() // Вызываем колбэк для инвалидации кэша
      toast.success('Товар удален', { id: toastId })
    } catch (error) {
      toast.error('Ошибка при удалении', { id: toastId })
    } finally {
      setIsUpdating(false)
    }
  }

  const handleMoveToWishlist = () => {
    // TODO: Implement wishlist functionality
    toast.info('Список желаний будет добавлен')
  }

  return (
    <div className="flex items-center space-x-4 p-4 bg-white rounded-lg border border-gray-200">
      {/* Product Image */}
      <Link to={`/product/${item.product_id}`} className="flex-shrink-0">
        <div className="w-20 h-20 bg-gray-100 rounded-lg overflow-hidden">
          {/* Placeholder for product image */}
          <div className="w-full h-full flex items-center justify-center text-gray-400">
            <span className="text-2xl">🦊</span>
          </div>
        </div>
      </Link>

      {/* Product Info */}
      <div className="flex-1 min-w-0">
        <Link 
          to={`/product/${item.product_id}`}
          className="text-lg font-medium text-gray-900 hover:text-primary-600 transition-colors"
        >
          {item.product_name}
        </Link>
        <p className="text-sm text-gray-500 mt-1">
          Цена: {formatPrice(item.price)}
        </p>
      </div>

      {/* Quantity Controls */}
      <div className="flex items-center space-x-2">
        <button
          onClick={() => handleQuantityChange(item.quantity - 1)}
          disabled={isUpdating || item.quantity <= 1}
          className="p-1 rounded-full hover:bg-gray-100 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
        >
          <Minus className="w-4 h-4" />
        </button>
        
        <span className="w-12 text-center font-medium">
          {item.quantity}
        </span>
        
        <button
          onClick={() => handleQuantityChange(item.quantity + 1)}
          disabled={isUpdating}
          className="p-1 rounded-full hover:bg-gray-100 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
        >
          <Plus className="w-4 h-4" />
        </button>
      </div>

      {/* Subtotal */}
      <div className="text-right">
        <div className="text-lg font-semibold text-gray-900">
          {formatPrice(item.subtotal)}
        </div>
      </div>

      {/* Actions */}
      <div className="flex items-center space-x-2">
        <button
          onClick={handleMoveToWishlist}
          className="p-2 text-gray-400 hover:text-red-500 transition-colors"
          title="В избранное"
        >
          <Heart className="w-5 h-5" />
        </button>
        
        <button
          onClick={handleRemove}
          disabled={isUpdating}
          className="p-2 text-gray-400 hover:text-red-500 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          title="Удалить"
        >
          <Trash2 className="w-5 h-5" />
        </button>
      </div>
    </div>
  )
}

export default CartItem