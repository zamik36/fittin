import React from 'react'
import { useParams } from 'react-router-dom'
import { useQuery } from 'react-query'
import { productsAPI } from '../utils/api'
import Layout from '../components/Layout/Layout'
import ProductRecommendations from '../components/Catalog/ProductRecommendations' // НОВЫЙ КОМПОНЕНТ
import { Loader } from 'lucide-react'
import { formatPrice } from '../utils/format'

const ProductDetailPage = () => {
  const { id } = useParams()
  
  const { data: product, isLoading, isError } = useQuery(
    ['product', id],
    () => productsAPI.getProduct(id).then(res => res.data)
  )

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

            <button className="btn-primary w-full max-w-sm py-3 text-lg">
              Добавить в корзину
            </button>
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