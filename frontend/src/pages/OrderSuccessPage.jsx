import React, { useEffect } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { useQueryClient } from 'react-query';
import { CheckCircle2 } from 'lucide-react';
import Layout from '../components/Layout/Layout';

const OrderSuccessPage = () => {
  const queryClient = useQueryClient();
  const [searchParams] = useSearchParams();
  const orderNumber = searchParams.get('order_number');

  useEffect(() => {
    queryClient.invalidateQueries('orders');
  }, [queryClient]);

  return (
    <Layout>
      <div className="min-h-[60vh] flex items-center justify-center bg-gray-50">
        <div className="text-center bg-white p-10 rounded-xl shadow-strong border border-gray-200">
          <CheckCircle2 className="w-20 h-20 text-green-500 mx-auto mb-6" />
          <h1 className="text-3xl font-serif font-bold text-gray-900 mb-2">
            Оплата прошла успешно!
          </h1>
          <p className="text-gray-600 mb-4">
            Спасибо за ваш заказ! Информация о заказе отправлена на вашу почту.
          </p>
          {orderNumber && (
            <p className="text-lg font-medium text-gray-800 mb-8">
              Номер вашего заказа: <span className="text-primary-600">{orderNumber}</span>
            </p>
          )}
          <div className="flex justify-center space-x-4">
            <Link to="/catalog" className="btn-outline">
              Продолжить покупки
            </Link>
            <Link to="/orders" className="btn-primary">
              Перейти к моим заказам
            </Link>
          </div>
        </div>
      </div>
    </Layout>
  );
};

export default OrderSuccessPage;