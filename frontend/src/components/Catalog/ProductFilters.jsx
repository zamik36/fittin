import React, { useState } from 'react'
import { Filter, X, ChevronDown } from 'lucide-react'
import { formatPrice } from '../../utils/format'

const ProductFilters = ({ 
  filters, 
  onFiltersChange, 
  categories = [], 
  isLoading = false 
}) => {
  const [isOpen, setIsOpen] = useState(false)
  const [localFilters, setLocalFilters] = useState(filters)

  const handleFilterChange = (key, value) => {
    const newFilters = { ...localFilters, [key]: value, page: 1 }
    setLocalFilters(newFilters)
  }

  const handleApplyFilters = () => {
    onFiltersChange(localFilters)
    setIsOpen(false)
  }

  const handleResetFilters = () => {
    const resetFilters = {
      category_id: null,
      min_price: null,
      max_price: null,
      sort_by: 'name',
      sort_desc: false,
      page: 1,
      page_size: 20,
    }
    setLocalFilters(resetFilters)
    onFiltersChange(resetFilters)
    setIsOpen(false)
  }

  const hasActiveFilters = () => {
    return (
      localFilters.category_id ||
      localFilters.min_price ||
      localFilters.max_price ||
      localFilters.sort_by !== 'name' ||
      localFilters.sort_desc
    )
  }

  return (
    <div className="bg-white rounded-lg shadow-soft border border-gray-200">
      {/* Mobile Filter Toggle */}
      <div className="lg:hidden">
        <button
          onClick={() => setIsOpen(!isOpen)}
          className="w-full flex items-center justify-between p-4 text-gray-700 hover:text-primary-600 transition-colors"
        >
          <div className="flex items-center space-x-2">
            <Filter className="w-5 h-5" />
            <span className="font-medium">Фильтры</span>
            {hasActiveFilters() && (
              <span className="px-2 py-1 bg-primary-100 text-primary-600 text-xs rounded-full">
                Активно
              </span>
            )}
          </div>
          <ChevronDown className={`w-5 h-5 transition-transform ${isOpen ? 'rotate-180' : ''}`} />
        </button>
      </div>

      {/* Desktop Filters */}
      <div className={`${isOpen ? 'block' : 'hidden'} lg:block`}>
        <div className="p-4 lg:p-6 space-y-6">
          {/* Categories */}
          <div>
            <h3 className="text-lg font-medium text-gray-900 mb-3">Категории</h3>
            <div className="space-y-2">
              <label className="flex items-center">
                <input
                  type="radio"
                  name="category"
                  checked={!localFilters.category_id}
                  onChange={() => handleFilterChange('category_id', null)}
                  className="mr-3 text-primary-600 focus:ring-primary-500"
                />
                <span className="text-gray-700">Все категории</span>
              </label>
              {categories.map((category) => (
                <label key={category.id} className="flex items-center">
                  <input
                    type="radio"
                    name="category"
                    checked={localFilters.category_id === category.id}
                    onChange={() => handleFilterChange('category_id', category.id)}
                    className="mr-3 text-primary-600 focus:ring-primary-500"
                  />
                  <span className="text-gray-700">{category.name}</span>
                </label>
              ))}
            </div>
          </div>

          {/* Price Range */}
          <div>
            <h3 className="text-lg font-medium text-gray-900 mb-3">Цена</h3>
            <div className="space-y-3">
              <div className="flex items-center space-x-2">
                <input
                  type="number"
                  placeholder="От"
                  value={localFilters.min_price || ''}
                  onChange={(e) => handleFilterChange('min_price', e.target.value ? Number(e.target.value) : null)}
                  className="input flex-1"
                />
                <span className="text-gray-500">—</span>
                <input
                  type="number"
                  placeholder="До"
                  value={localFilters.max_price || ''}
                  onChange={(e) => handleFilterChange('max_price', e.target.value ? Number(e.target.value) : null)}
                  className="input flex-1"
                />
              </div>
              <div className="text-sm text-gray-500">
                {localFilters.min_price && localFilters.max_price && (
                  <span>
                    {formatPrice(localFilters.min_price)} — {formatPrice(localFilters.max_price)}
                  </span>
                )}
              </div>
            </div>
          </div>

          {/* Sort */}
          <div>
            <h3 className="text-lg font-medium text-gray-900 mb-3">Сортировка</h3>
            <div className="space-y-2">
              <label className="flex items-center">
                <input
                  type="radio"
                  name="sort"
                  checked={localFilters.sort_by === 'name' && !localFilters.sort_desc}
                  onChange={() => handleFilterChange('sort_by', 'name')}
                  className="mr-3 text-primary-600 focus:ring-primary-500"
                />
                <span className="text-gray-700">По названию (А-Я)</span>
              </label>
              <label className="flex items-center">
                <input
                  type="radio"
                  name="sort"
                  checked={localFilters.sort_by === 'name' && localFilters.sort_desc}
                  onChange={() => {
                    handleFilterChange('sort_by', 'name')
                    handleFilterChange('sort_desc', true)
                  }}
                  className="mr-3 text-primary-600 focus:ring-primary-500"
                />
                <span className="text-gray-700">По названию (Я-А)</span>
              </label>
              <label className="flex items-center">
                <input
                  type="radio"
                  name="sort"
                  checked={localFilters.sort_by === 'price' && !localFilters.sort_desc}
                  onChange={() => handleFilterChange('sort_by', 'price')}
                  className="mr-3 text-primary-600 focus:ring-primary-500"
                />
                <span className="text-gray-700">По цене (по возрастанию)</span>
              </label>
              <label className="flex items-center">
                <input
                  type="radio"
                  name="sort"
                  checked={localFilters.sort_by === 'price' && localFilters.sort_desc}
                  onChange={() => {
                    handleFilterChange('sort_by', 'price')
                    handleFilterChange('sort_desc', true)
                  }}
                  className="mr-3 text-primary-600 focus:ring-primary-500"
                />
                <span className="text-gray-700">По цене (по убыванию)</span>
              </label>
            </div>
          </div>

          {/* Actions */}
          <div className="flex flex-col space-y-2 pt-4 border-t border-gray-200">
            <button
              onClick={handleApplyFilters}
              disabled={isLoading}
              className="w-full btn-primary"
            >
              Применить фильтры
            </button>
            {hasActiveFilters() && (
              <button
                onClick={handleResetFilters}
                className="w-full btn-outline"
              >
                Сбросить фильтры
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

export default ProductFilters