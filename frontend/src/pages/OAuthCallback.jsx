import React, { useEffect } from 'react';
import { useSearchParams, useNavigate } from 'react-router-dom';
import { useQueryClient } from 'react-query';
import { authUtils } from '../utils/auth';
import { Loader } from 'lucide-react';
import toast from 'react-hot-toast';

const OAuthCallback = () => {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const queryClient = useQueryClient();

  useEffect(() => {
    const accessToken = searchParams.get('access_token');
    const refreshToken = searchParams.get('refresh_token');

    if (accessToken) {
      // Сохраняем токены
      authUtils.setTokens(accessToken, refreshToken);
      
      // Сбрасываем кэш, чтобы приложение обновило данные о пользователе и корзине
      queryClient.invalidateQueries(); 
      
      toast.success('Авторизация прошла успешно!');
      
      // Перенаправляем на главную страницу
      navigate('/');
    } else {
      toast.error('Ошибка авторизации. Попробуйте снова.');
      navigate('/login');
    }
  }, [searchParams, navigate, queryClient]);

  return (
    <div className="flex justify-center items-center h-screen bg-gray-50">
      <Loader className="w-10 h-10 animate-spin text-primary-600" />
      <p className="ml-4 text-lg">Выполняется вход...</p>
    </div>
  );
};

export default OAuthCallback;