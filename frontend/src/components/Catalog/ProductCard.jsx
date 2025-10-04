import React from 'react'
import { Link } from 'react-router-dom'
import { ShoppingCart, Heart, Eye } from 'lucide-react'
import { formatPrice } from '../../utils/format'
import { cartAPI } from '../../utils/api'
import { authUtils } from '../../utils/auth'
import toast from 'react-hot-toast'
import { useQueryClient } from 'react-query' 

const ProductCard = ({ product }) => {
  const queryClient = useQueryClient()

  const handleAddToCart = async (e) => {
    e.preventDefault()
    e.stopPropagation()

    if (!authUtils.isAuthenticated()) {
      toast.error('Необходимо войти в систему')
      return
    }

    try {
      await cartAPI.addToCart({
        product_id: product.id,
        quantity: 1,
      })
      await queryClient.invalidateQueries('cart')
      toast.success('Товар добавлен в корзину')
    } catch (error) {
      toast.error('Ошибка при добавлении в корзину')
    }
  }

  const handleQuickView = (e) => {
    e.preventDefault()
    e.stopPropagation()
    // TODO: Implement quick view modal
    toast.info('Быстрый просмотр будет добавлен')
  }

  const handleAddToWishlist = (e) => {
    e.preventDefault()
    e.stopPropagation()
    // TODO: Implement wishlist
    toast.info('Список желаний будет добавлен')
  }

  return (
    <Link to={`/product/${product.id}`} className="group">
      <div className="card-hover p-4">
        {/* Product Image */}
        <div className="relative aspect-square mb-4 bg-gray-100 rounded-lg overflow-hidden">
          {product.image_url ? (
            <img
              src={product.image_url}
              alt={product.name}
              className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
            />
          ) : (
            <div className="w-full h-full flex items-center justify-center text-gray-400">
              <span className="text-4xl">🦊</span>
            </div>
          )}
          
          {/* Quick Actions */}
          <div className="absolute top-2 right-2 opacity-0 group-hover:opacity-100 transition-opacity duration-200">
            <div className="flex flex-col space-y-2">
              <button
                onClick={handleQuickView}
                className="p-2 bg-white rounded-full shadow-medium hover:bg-gray-50 transition-colors"
                title="Быстрый просмотр"
              >
                <Eye className="w-4 h-4 text-gray-600" />
              </button>
              <button
                onClick={handleAddToWishlist}
                className="p-2 bg-white rounded-full shadow-medium hover:bg-gray-50 transition-colors"
                title="В избранное"
              >
                <Heart className="w-4 h-4 text-gray-600" />
              </button>
            </div>
          </div>

          {/* Status Badge */}
          {!product.is_active && (
            <div className="absolute top-2 left-2">
              <span className="px-2 py-1 bg-red-500 text-white text-xs rounded-full">
                Недоступен
              </span>
            </div>
          )}
        </div>

        {/* Product Info */}
        <div className="space-y-2">
          <h3 className="font-medium text-gray-900 group-hover:text-primary-600 transition-colors line-clamp-2">
            {product.name}
          </h3>
          
          <div className="flex items-center justify-between">
            <span className="text-lg font-semibold text-gray-900">
              {formatPrice(product.price)}
            </span>
            
            <button
              onClick={handleAddToCart}
              disabled={!product.is_active}
              className="p-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 disabled:bg-gray-300 disabled:cursor-not-allowed transition-colors"
              title="Добавить в корзину"
            >
              <ShoppingCart className="w-4 h-4" />
            </button>
          </div>

          {/* Stock Status */}
          {product.stock_quantity !== undefined && (
            <div className="text-sm text-gray-500">
              {product.stock_quantity > 0 ? (
                <span className="text-green-600">В наличии ({product.stock_quantity} шт.)</span>
              ) : (
                <span className="text-red-600">Нет в наличии</span>
              )}
            </div>
          )}
        </div>
      </div>
    </Link>
  )
}

export default ProductCard