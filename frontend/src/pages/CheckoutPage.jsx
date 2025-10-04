import React, { useState, useEffect, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { useForm } from 'react-hook-form';
import { useQuery, useQueryClient } from 'react-query';
import { Mail, Phone, MapPin, Home, Hash, Loader } from 'lucide-react';
import { ordersAPI, authAPI, integrationsAPI } from '../utils/api';
import { authUtils } from '../utils/auth';
import Layout from '../components/Layout/Layout';
import toast from 'react-hot-toast';

// --- НОВЫЙ КОД: Хук для "отложенного" выполнения (debouncing) ---
const useDebounce = (value, delay) => {
  const [debouncedValue, setDebouncedValue] = useState(value);

  useEffect(() => {
    const handler = setTimeout(() => {
      setDebouncedValue(value);
    }, delay);

    return () => {
      clearTimeout(handler);
    };
  }, [value, delay]);

  return debouncedValue;
};

const CheckoutPage = () => {
  const [isLoading, setIsLoading] = useState(false);
  const navigate = useNavigate();
  const queryClient = useQueryClient();

  // --- НОВЫЙ КОД: Состояния для подсказок DaData ---
  const [addressQuery, setAddressQuery] = useState('');
  const [suggestions, setSuggestions] = useState([]);
  const [isSuggesting, setIsSuggesting] = useState(false);
  const debouncedAddressQuery = useDebounce(addressQuery, 500); // Задержка в 500ms

  const { data: user } = useQuery('currentUser', () =>
    authAPI.getMe().then((res) => res.data)
  );

  const {
    register,
    handleSubmit,
    setValue, // <-- Добавляем setValue из react-hook-form
    watch,
    formState: { errors },
  } = useForm({
    defaultValues: {
      contact_email: user?.email || '',
    },
  });
  
  // Следим за полем адреса
  const addressValue = watch('delivery_address');
  useEffect(() => {
    setAddressQuery(addressValue);
  }, [addressValue]);

  // --- НОВЫЙ КОД: Эффект для загрузки подсказок ---
  useEffect(() => {
    if (debouncedAddressQuery && debouncedAddressQuery.length > 2) {
      const fetchSuggestions = async () => {
        setIsSuggesting(true);
        try {
          const response = await integrationsAPI.suggestAddress(debouncedAddressQuery);
          setSuggestions(response.data);
        } catch (error) {
          console.error("Failed to fetch address suggestions", error);
          setSuggestions([]);
        } finally {
          setIsSuggesting(false);
        }
      };
      fetchSuggestions();
    } else {
      setSuggestions([]);
    }
  }, [debouncedAddressQuery]);

  // --- НОВЫЙ КОД: Обработчик выбора подсказки ---
  const handleSuggestionClick = (suggestion) => {
    setValue('delivery_address', suggestion.value, { shouldValidate: true });
    if (suggestion.city) setValue('delivery_city', suggestion.city, { shouldValidate: true });
    if (suggestion.postal_code) setValue('delivery_postal_code', suggestion.postal_code, { shouldValidate: true });
    setSuggestions([]); // Прячем список после выбора
  };

  const onSubmit = async (data) => {
    setIsLoading(true)
    const toastId = toast.loading('Создаем заказ...')

    const orderData = {
      delivery_address: data.delivery_address,
      delivery_city: data.delivery_city,
      delivery_postal_code: data.delivery_postal_code,
      contact_phone: data.contact_phone,
      contact_email: data.contact_email,
      customer_notes: data.customer_notes || null,
    }

    try {
      const response = await ordersAPI.createOrder(orderData)
      const { payment_url } = response.data

      toast.success('Заказ создан! Перенаправляем на оплату...', {
        id: toastId,
      })

      await queryClient.invalidateQueries('cart')
      window.location.href = payment_url
    } catch (error) {
      toast.error(authUtils.formatValidationErrors(error), { id: toastId })
      setIsLoading(false)
    }
  }

  return (
    <Layout>
      <div className="min-h-screen bg-gray-50 py-12">
        <div className="max-w-2xl mx-auto px-4 sm:px-6 lg:px-8">
          <h1 className="text-3xl font-serif font-bold text-gray-900 mb-8">
            Оформление заказа
          </h1>
          <div className="bg-white rounded-lg shadow-soft p-8">
            <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
              {/* Контактные данные */}
              <h2 className="text-xl font-semibold border-b pb-2 mb-4">
                Контактные данные
              </h2>
              <div>
                <label htmlFor="contact_email" className="label">Email</label>
                <div className="relative">
                  <Mail className="input-icon" />
                  <input
                    {...register('contact_email', {
                      required: 'Email обязателен',
                      pattern: {
                        value: /^[^\s@]+@[^\s@]+\.[^\s@]+$/,
                        message: 'Неверный формат email',
                      },
                    })}
                    type="email"
                    className="input pl-10"
                    placeholder="your@email.com"
                  />
                </div>
                {errors.contact_email && <p className="error-text">{errors.contact_email.message}</p>}
              </div>
              <div>
                <label htmlFor="contact_phone" className="label">Телефон</label>
                <div className="relative">
                  <Phone className="input-icon" />
                  <input
                    {...register('contact_phone', {
                      required: 'Телефон обязателен',
                      pattern: {
                        value: /^\+?[0-9]{10,15}$/,
                        message: 'Неверный формат телефона (+7...)'
                      }
                    })}
                    type="tel"
                    className="input pl-10"
                    placeholder="+7 (999) 123-45-67"
                  />
                </div>
                {errors.contact_phone && <p className="error-text">{errors.contact_phone.message}</p>}
              </div>

              {/* Адрес доставки */}
              <h2 className="text-xl font-semibold border-b pb-2 mb-4 pt-4">
                Адрес доставки
              </h2>
              <div>
                <label htmlFor="delivery_address" className="label">Адрес (начните вводить)</label>
                <div className="relative">
                  <Home className="input-icon" />
                  <input
                    {...register('delivery_address', { required: 'Адрес обязателен', minLength: { value: 10, message: 'Минимум 10 символов' } })}
                    className="input pl-10"
                    placeholder="Город, улица, дом, квартира"
                    autoComplete="off" // Важно для работы подсказок
                  />
                  {isSuggesting && <Loader className="absolute right-3 top-1/2 -translate-y-1/2 w-5 h-5 animate-spin text-gray-400" />}
                </div>

                {/* --- НОВЫЙ КОД: Отображение подсказок --- */}
                {suggestions.length > 0 && (
                  <ul className="absolute z-10 w-full bg-white border border-gray-300 rounded-md mt-1 shadow-lg max-h-60 overflow-y-auto">
                    {suggestions.map((s, index) => (
                      <li
                        key={index}
                        onClick={() => handleSuggestionClick(s)}
                        className="px-4 py-2 cursor-pointer hover:bg-gray-100"
                      >
                        {s.value}
                      </li>
                    ))}
                  </ul>
                )}
                {errors.delivery_address && <p className="error-text">{errors.delivery_address.message}</p>}
              </div>

              <div>
                <label htmlFor="delivery_city" className="label">Город</label>
                <div className="relative">
                  <MapPin className="input-icon" />
                  <input
                    {...register('delivery_city', { required: 'Город обязателен' })}
                    className="input pl-10"
                    placeholder="Москва"
                  />
                </div>
                {errors.delivery_city && <p className="error-text">{errors.delivery_city.message}</p>}
              </div>
              
              <div>
                <label htmlFor="delivery_postal_code" className="label">Почтовый индекс</label>
                <div className="relative">
                  <Hash className="input-icon" />
                  <input
                    {...register('delivery_postal_code', { required: 'Индекс обязателен' })}
                    className="input pl-10"
                    placeholder="123456"
                  />
                </div>
                {errors.delivery_postal_code && <p className="error-text">{errors.delivery_postal_code.message}</p>}
              </div>
              
              {/* Примечания */}
              <div>
                <label htmlFor="customer_notes" className="label">Примечания к заказу</label>
                <textarea
                    {...register('customer_notes')}
                    rows="3"
                    className="input"
                    placeholder="Например, код домофона или удобное время для звонка"
                ></textarea>
              </div>

              <button
                type="submit"
                disabled={isLoading}
                className="w-full btn-primary py-3 text-base"
              >
                {isLoading ? 'Обработка...' : 'Оформить и оплатить'}
              </button>
            </form>
          </div>
        </div>
      </div>
    </Layout>
  )
}

export default CheckoutPage