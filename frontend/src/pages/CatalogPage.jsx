import React, { useState, useEffect } from 'react'
import { useSearchParams } from 'react-router-dom'
import { useQuery, useQueryClient } from 'react-query'
import { Search, Grid, List, Loader } from 'lucide-react'
import Layout from '../components/Layout/Layout'
import ProductCard from '../components/Catalog/ProductCard'
import ProductFilters from '../components/Catalog/ProductFilters'
import { productsAPI, categoriesAPI } from '../utils/api'

const CatalogPage = () => {
  const [searchParams, setSearchParams] = useSearchParams()
  const queryClient = useQueryClient()
  const [viewMode, setViewMode] = useState('grid')
  
  // Инициализируем фильтры из URL или по умолчанию
  const [filters, setFilters] = useState({
    category_id: searchParams.get('category') ? Number(searchParams.get('category')) : null,
    search: searchParams.get('search') || null,
    min_price: null,
    max_price: null,
    sort_by: 'name',
    sort_desc: false,
    page: 1,
    page_size: 12,
  })

  // Fetch categories
  const { data: categoriesData } = useQuery(
    'categories',
    () => categoriesAPI.getCategories().then(res => res.data),
    { staleTime: 5 * 60 * 1000 }
  )

  // Fetch products
  const { data: productsData, isLoading, isError, isPreviousData } = useQuery(
    ['products', filters],
    () => productsAPI.getProducts(filters).then(res => res.data),
    { keepPreviousData: true }
  )

  const handleFiltersChange = (newFilters) => {
    setFilters(newFilters)
    
    // Update URL params
    const params = new URLSearchParams()
    if (newFilters.category_id) params.set('category', newFilters.category_id)
    if (newFilters.search) params.set('search', newFilters.search)
    setSearchParams(params, { replace: true })
  }

  const handleSearch = (e) => {
    if (e.key === 'Enter') {
      const searchValue = e.target.value
      handleFiltersChange({ ...filters, search: searchValue || null, category_id: null, page: 1 })
    }
  }

  // Prefetch next page
  useEffect(() => {
    if (!isPreviousData && productsData?.total_pages > filters.page) {
      queryClient.prefetchQuery(['products', { ...filters, page: filters.page + 1 }], () =>
        productsAPI.getProducts({ ...filters, page: filters.page + 1 })
      )
    }
  }, [productsData, isPreviousData, filters, queryClient])


  const products = productsData?.items || []
  const total = productsData?.total || 0
  const totalPages = productsData?.total_pages || 0

  return (
    <Layout>
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-serif font-bold text-gray-900 mb-4">
            Каталог товаров
          </h1>
          <div className="max-w-md">
            <div className="relative">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-5 h-5" />
              <input
                type="text"
                placeholder="Поиск товаров..."
                defaultValue={filters.search || ''}
                onKeyPress={handleSearch}
                className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
              />
            </div>
          </div>
        </div>

        <div className="flex flex-col lg:flex-row gap-8">
          <div className="lg:w-1/4">
            <ProductFilters
              filters={filters}
              onFiltersChange={handleFiltersChange}
              categories={categoriesData || []}
              isLoading={isLoading}
            />
          </div>

          <div className="lg:w-3/4">
            <div className="flex items-center justify-between mb-6">
              <p className="text-gray-600">
                {isLoading ? 'Загрузка...' : `Найдено товаров: ${total}`}
              </p>
              <div className="flex items-center space-x-2">
                {/* ... view mode buttons ... */}
              </div>
            </div>

            {isLoading && (
              <div className="flex items-center justify-center h-96">
                <Loader className="w-8 h-8 animate-spin text-primary-600" />
              </div>
            )}

            {isError && (
              <div className="text-center py-12 text-red-600">
                Ошибка при загрузке товаров.
              </div>
            )}

            {!isLoading && !isError && products.length === 0 && (
              <div className="text-center py-12">
                 <p>Товары не найдены. Попробуйте изменить фильтры.</p>
              </div>
            )}

            {!isLoading && !isError && products.length > 0 && (
              <>
                <div className={`grid gap-6 ${
                  viewMode === 'grid' 
                    ? 'grid-cols-1 sm:grid-cols-2 lg:grid-cols-3' 
                    : 'grid-cols-1'
                }`}>
                  {products.map((product) => (
                    <ProductCard key={product.id} product={product} />
                  ))}
                </div>

                {totalPages > 1 && (
                  <div className="flex items-center justify-center space-x-2 mt-8">
                    <button
                      onClick={() => handleFiltersChange({ ...filters, page: filters.page - 1 })}
                      disabled={filters.page <= 1}
                      className="btn-outline disabled:opacity-50 disabled:cursor-not-allowed"
                    >
                      Назад
                    </button>
                    <span>Стр. {filters.page} из {totalPages}</span>
                    <button
                      onClick={() => handleFiltersChange({ ...filters, page: filters.page + 1 })}
                      disabled={filters.page >= totalPages}
                      className="btn-outline disabled:opacity-50 disabled:cursor-not-allowed"
                    >
                      Вперед
                    </button>
                  </div>
                )}
              </>
            )}
          </div>
        </div>
      </div>
    </Layout>
  )
}

export default CatalogPage