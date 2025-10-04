import React from 'react'
import { Link } from 'react-router-dom'
import { ArrowRight, Star, Shield, Truck, Headphones } from 'lucide-react'
import Layout from '../components/Layout/Layout'

const HomePage = () => {
  const features = [
    {
      icon: <Star className="w-8 h-8" />,
      title: 'Премиальное качество',
      description: 'Только оригинальные меховые изделия от проверенных производителей'
    },
    {
      icon: <Shield className="w-8 h-8" />,
      title: 'Гарантия качества',
      description: 'Официальная гарантия на все товары до 2 лет'
    },
    {
      icon: <Truck className="w-8 h-8" />,
      title: 'Быстрая доставка',
      description: 'Доставка по всей России в течение 1-3 дней'
    },
    {
      icon: <Headphones className="w-8 h-8" />,
      title: 'Поддержка 24/7',
      description: 'Наши консультанты всегда готовы помочь с выбором'
    }
  ]

  const categories = [
    { id: 1, name: 'Шубы', image: '🦊', count: '50+ товаров' },
    { id: 2, name: 'Пальто', image: '🧥', count: '30+ товаров' },
    { id: 3, name: 'Жакеты', image: '👔', count: '25+ товаров' },
    { id: 4, name: 'Аксессуары', image: '🧣', count: '15+ товаров' },
  ]

  return (
    <Layout>
      {/* Hero Section */}
      <section className="relative bg-gradient-to-br from-primary-50 to-primary-100 py-20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center">
            <h1 className="text-4xl md:text-6xl font-serif font-bold text-gray-900 mb-6">
              Меха и шубы
            </h1>
            <p className="text-xl text-gray-600 mb-8 max-w-3xl mx-auto">
              Интернет-магазин премиальных меховых изделий. 
              Натуральные материалы, эксклюзивные модели, 
              индивидуальный подход к каждому клиенту.
            </p>
            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <Link to="/catalog" className="btn-primary text-lg px-8 py-3">
                Смотреть каталог
                <ArrowRight className="ml-2 w-5 h-5" />
              </Link>
              <Link to="/about" className="btn-outline text-lg px-8 py-3">
                О нас
              </Link>
            </div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-16 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-12">
            <h2 className="text-3xl font-serif font-bold text-gray-900 mb-4">
              Почему выбирают нас
            </h2>
            <p className="text-lg text-gray-600 max-w-2xl mx-auto">
              Мы предлагаем не просто товары, а полный сервис для вашего комфорта
            </p>
          </div>
          
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8">
            {features.map((feature, index) => (
              <div key={index} className="text-center">
                <div className="inline-flex items-center justify-center w-16 h-16 bg-primary-100 text-primary-600 rounded-full mb-4">
                  {feature.icon}
                </div>
                <h3 className="text-xl font-semibold text-gray-900 mb-2">
                  {feature.title}
                </h3>
                <p className="text-gray-600">
                  {feature.description}
                </p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Categories Section */}
      <section className="py-16 bg-gray-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-12">
            <h2 className="text-3xl font-serif font-bold text-gray-900 mb-4">
              Категории товаров
            </h2>
            <p className="text-lg text-gray-600 max-w-2xl mx-auto">
              Выберите подходящую категорию и найдите идеальное изделие
            </p>
          </div>
          
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            {categories.map((category) => (
              <Link
                key={category.id}
                to={`/catalog?category=${category.id}`}
                className="group card-hover p-6 text-center"
              >
                <div className="text-6xl mb-4">{category.image}</div>
                <h3 className="text-xl font-semibold text-gray-900 mb-2 group-hover:text-primary-600 transition-colors">
                  {category.name}
                </h3>
                <p className="text-gray-500">{category.count}</p>
              </Link>
            ))}
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-16 bg-primary-600">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <h2 className="text-3xl font-serif font-bold text-white mb-4">
            Готовы найти свое идеальное изделие?
          </h2>
          <p className="text-xl text-primary-100 mb-8 max-w-2xl mx-auto">
            Просмотрите наш каталог и воспользуйтесь AI-рекомендациями 
            для подбора идеального варианта
          </p>
          <Link to="/catalog" className="btn bg-white text-primary-600 hover:bg-gray-50 text-lg px-8 py-3">
            Перейти в каталог
            <ArrowRight className="ml-2 w-5 h-5" />
          </Link>
        </div>
      </section>
    </Layout>
  )
}

export default HomePage