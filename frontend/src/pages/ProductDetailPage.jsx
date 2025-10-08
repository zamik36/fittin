import React from 'react'
import { useParams } from 'react-router-dom'
import { useQuery, useQueryClient } from 'react-query'
import { productsAPI, cartAPI } from '../utils/api'
import { authUtils } from '../utils/auth'
import Layout from '../components/Layout/Layout'
import toast from 'react-hot-toast'
import { ShoppingCart } from 'lucide-react'
import ProductRecommendations from '../components/Catalog/ProductRecommendations'
import { Loader } from 'lucide-react'
import { formatPrice } from '../utils/format'

const ProductDetailPage = () => {
  const { id } = useParams()
  const queryClient = useQueryClient()
  
  const { data: product, isLoading, isError } = useQuery(
    ['product', id],
    () => productsAPI.getProduct(id).then(res => res.data)
  )

  const handleAddToCart = async () => {
    if (!authUtils.isAuthenticated()) {
      toast.error('Необходимо войти в систему')
      return
    }

    if (!product) return;

    try {
      await cartAPI.addToCart({
        product_id: product.id,
        quantity: 1,
      })
      await queryClient.invalidateQueries('cart')
      toast.success(`${product.name} добавлен в корзину`)
    } catch (error) {
      console.error("Ошибка при добавлении в корзину:", error)
    }
  }

  if (isLoading) {
    return (
      <Layout>
        <div className="flex justify-center items-center h-screen">
          <Loader className="w-10 h-10 animate-spin text-primary-600" />
        </div>
      </Layout>
    )
  }

  if (isError || !product) {
    return (
      <Layout>
        <div className="text-center py-20">
          <h2 className="text-2xl font-bold">Товар не найден</h2>
          <p className="text-gray-600 mt-2">Не удалось загрузить информацию о товаре.</p>
        </div>
      </Layout>
    )
  }

  return (
    <Layout>
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-12">
          {/* Product Image */}
          <div>
            <div className="aspect-square bg-gray-100 rounded-lg flex items-center justify-center">
              <span className="text-8xl">🦊</span>
            </div>
          </div>
          
          {/* Product Info */}
          <div>
            <h1 className="text-4xl font-serif font-bold text-gray-900 mb-4">{product.name}</h1>
            <p className="text-3xl font-semibold text-primary-600 mb-6">{formatPrice(product.price)}</p>
            <p className="text-gray-700 leading-relaxed mb-6">{product.description}</p>
            
            {product.characteristics.length > 0 && (
              <div className="mb-6">
                <h3 className="font-semibold text-lg mb-2">Характеристики:</h3>
                <ul className="list-disc list-inside text-gray-600 space-y-1">
                  {product.characteristics.map(char => (
                    <li key={char.key}><strong>{char.key}:</strong> {char.value}</li>
                  ))}
                </ul>
              </div>
            )}

            <button
              onClick={handleAddToCart}
              disabled={!product?.is_active}
              className="btn-primary w-full max-w-sm py-3 text-lg flex items-center justify-center disabled:bg-gray-300 disabled:cursor-not-allowed"
            >
              <ShoppingCart className="w-5 h-5 mr-2" />
              Добавить в корзину
            </button>

            {!product?.is_active && (
                <p className="text-red-600 mt-4">Товара нет в наличии</p>
            )}
          </div>
        </div>
        
        {/* Recommendations */}
        <div className="mt-20">
          <ProductRecommendations productId={id} />
        </div>
      </div>
    </Layout>
  )
}

export default ProductDetailPage