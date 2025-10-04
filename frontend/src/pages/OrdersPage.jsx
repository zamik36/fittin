import React from 'react';
import { useQuery } from 'react-query';
import { Link } from 'react-router-dom';
import { Loader, Package } from 'lucide-react';
import { ordersAPI } from '../utils/api';
import Layout from '../components/Layout/Layout';
import { formatPrice, formatDateTime } from '../utils/format';

const OrdersPage = () => {
  // Используем 'orders' как ключ кэша, который мы инвалидировали
  const { data: orders, isLoading, isError } = useQuery('orders', () =>
    ordersAPI.getOrders().then((res) => res.data)
  );

  const renderStatus = (status) => {
    const statusClasses = {
      pending: 'bg-yellow-100 text-yellow-800',
      paid: 'bg-green-100 text-green-800',
      shipped: 'bg-blue-100 text-blue-800',
      delivered: 'bg-indigo-100 text-indigo-800',
      cancelled: 'bg-red-100 text-red-800',
    };
    return (
      <span className={`px-2 py-1 text-xs font-medium rounded-full ${statusClasses[status] || 'bg-gray-100 text-gray-800'}`}>
        {status}
      </span>
    );
  };

  const renderContent = () => {
    if (isLoading) {
      return <div className="text-center py-20"><Loader className="w-8 h-8 animate-spin mx-auto" /></div>;
    }
    if (isError) {
      return <div className="text-center py-20 text-red-500">Ошибка загрузки заказов.</div>;
    }
    if (!orders || orders.length === 0) {
      return (
        <div className="text-center bg-white p-8 rounded-lg">
          <Package className="w-16 h-16 mx-auto text-gray-300 mb-4" />
          <h2 className="text-xl font-semibold">У вас пока нет заказов</h2>
          <p className="text-gray-500 mt-2 mb-6">Самое время это исправить!</p>
          <Link to="/catalog" className="btn-primary">Начать покупки</Link>
        </div>
      );
    }
    return (
      <div className="space-y-4">
        {orders.map((order) => (
          <div key={order.id} className="bg-white p-6 rounded-lg shadow-soft border border-gray-200">
            <div className="flex justify-between items-start mb-4">
              <div>
                <h3 className="font-bold text-lg">Заказ №{order.order_number}</h3>
                <p className="text-sm text-gray-500">от {formatDateTime(order.created_at)}</p>
              </div>
              <div className="text-right">
                <p className="font-bold text-lg">{formatPrice(order.total_amount)}</p>
                {renderStatus(order.status)}
              </div>
            </div>
            <div>
              <h4 className="font-semibold mb-2">Состав заказа:</h4>
              <ul className="list-disc list-inside text-sm text-gray-700">
                {order.items.map(item => (
                  <li key={item.product_id}>
                    {item.product_name} x {item.quantity} шт.
                  </li>
                ))}
              </ul>
            </div>
          </div>
        ))}
      </div>
    );
  };

  return (
    <Layout>
      <div className="min-h-screen bg-gray-50 py-8">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
          <h1 className="text-3xl font-serif font-bold text-gray-900 mb-8">
            Мои заказы
          </h1>
          {renderContent()}
        </div>
      </div>
    </Layout>
  );
};

export default OrdersPage;