import React from 'react'
import { useQuery } from 'react-query'
import { productsAPI } from '../../utils/api'
import ProductCard from './ProductCard'

const ProductRecommendations = ({ productId }) => {
  const { data: recommendations, isLoading } = useQuery(
    ['recommendations', productId],
    () => productsAPI.getRecommendations(productId, 4).then(res => res.data.products),
    {
      staleTime: 5 * 60 * 1000, // 5 minutes
    }
  )

  if (isLoading || !recommendations || recommendations.length === 0) {
    return null
  }

  return (
    <div>
      <h2 className="text-3xl font-serif font-bold text-gray-900 mb-6">
        Рекомендованные товары
      </h2>
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
        {recommendations.map(product => (
          <ProductCard key={product.id} product={product} />
        ))}
      </div>
    </div>
  )
}

export default ProductRecommendations