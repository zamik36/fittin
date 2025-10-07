
# 🛍️ Интернет-магазин "Меха и шубы"

[![FastAPI](https://img.shields.io/badge/FastAPI-0.117-009688?logo=fastapi)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18-61DAFB?logo=react)](https://reactjs.org/)
[![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python)](https://www.python.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-336791?logo=postgresql)](https://www.postgresql.org/)
[![Redis](https://img.shields.io/badge/Redis-7-DC382D?logo=redis)](https://redis.io/)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?logo=docker)](https://www.docker.com/)

Полнофункциональный интернет-магазин премиальных меховых изделий с современным frontend на React и мощным backend на FastAPI, включающий AI-рекомендации, OAuth-авторизацию и платежную интеграцию.

---

## 📋 Содержание

- [Возможности](#-возможности)
- [Архитектура](#-архитектура)
- [Технологический стек](#-технологический-стек)
- [Быстрый старт](#-быстрый-старт)
- [Документация API](#-документация-api)
- [Конфигурация](#-конфигурация)
- [Разработка](#-разработка)
- [Интеграции](#-интеграции)

---

## ✨ Возможности

### Frontend (React)
- 🎨 **Современный UI**: Красивый интерфейс с Tailwind CSS
- 📱 **Адаптивный дизайн**: Работает на всех устройствах
- 🔐 **Аутентификация**: Формы входа/регистрации, OAuth интеграция
- 🛍️ **Каталог товаров**: Фильтрация, поиск, сортировка, пагинация
- 🛒 **Корзина покупок**: Добавление, удаление, изменение количества
- 📦 **Заказы**: История заказов, отслеживание статуса
- 🤖 **AI-ассистент**: Консультант для помощи покупателям.
- ⚡ **Производительность**: Быстрая загрузка, оптимизированные запросы с помощью React Query

### Backend (FastAPI)
- ✅ **Аутентификация**: JWT-токены, OAuth (VK, Yandex)
- ✅ **Каталог товаров**: Иерархические категории, фильтрация, поиск, сортировка
- ✅ **Корзина**: Добавление, удаление, изменение количества товаров
- ✅ **Заказы**: Создание заказов с автоматической очисткой корзины
- ✅ **Платежи**: Интеграция с YooKassa для онлайн-оплаты

### AI и рекомендации
- 🤖 **LLM-ассистент**: AI-консультант для покупателей (GigaChat)
- 🎯 **Умные рекомендации**:
  - Content-based (по категории и цене)
  - Collaborative filtering (покупают вместе)
  - LLM-powered (персонализированные)
  - Hybrid (комбинация всех методов)
- 📝 **Генерация контента**: Автоматическое создание описаний товаров

### Интеграции
- 🌐 **OAuth**: VK и Yandex для быстрой регистрации
- 📍 **DaData**: Автоподсказки адресов доставки
- 💳 **YooKassa**: Онлайн-платежи
- 📧 **SMTP**: Email-уведомления о заказах
- 🧠 **GigaChat**: AI-ассистент и генерация контента

### Производительность
- ⚡ **Redis кеширование**: Категории, товары, рекомендации
- 🔄 **Celery**: Фоновые задачи (email, очистка корзин)
- 📊 **Индексы БД**: Оптимизированные запросы
- 🐳 **Docker**: Полная контейнеризация бэкенда

---

## 🏗️ Архитектура

```
app/
├── api/                    # API слой (FastAPI endpoints)
│   ├── v1/                # Версия API v1
│   └── schemas.py         # Pydantic модели
├── domain/                # Бизнес-логика
│   └── services/          # Сервисы (auth, orders, products, recommendations)
├── infrastructure/        # Инфраструктура
│   ├── database/          # SQLAlchemy модели и сессии
│   ├── repositories/      # Repository Pattern для БД
│   ├── integrations/      # Внешние сервисы (OAuth, Payment, LLM, SMTP)
│   ├── cache/            # Redis кеширование
│   └── celery_app.py     # Celery для фоновых задач
└── core/                 # Конфигурация
```

### Паттерны проектирования
- **Repository Pattern**: Абстракция работы с БД
- **Strategy Pattern**: Переключаемые стратегии рекомендаций
- **Factory Pattern**: Создание OAuth-провайдеров
- **Dependency Injection**: FastAPI Depends
- **Cache-Aside Pattern**: Redis кеширование

---

## 🛠️ Технологический стек

### Frontend
- **React** 18 - Современная библиотека для UI
- **React Router** 6 - Маршрутизация
- **React Query** 3 - Управление состоянием сервера
- **React Hook Form** 7 - Формы с валидацией
- **Tailwind CSS** 3 - Utility-first CSS фреймворк
- **Vite** - Быстрый сборщик
- **Axios** - HTTP-клиент

### Backend
- **FastAPI** - Современный асинхронный веб-фреймворк
- **SQLAlchemy** 2.0 - ORM с async support
- **Pydantic** 2 - Валидация данных
- **Alembic** - Миграции БД

### Базы данных
- **PostgreSQL** 15 - Основная БД
- **Redis** 7 - Кеширование и Celery broker

### Фоновые задачи
- **Celery** 5 - Распределенная очередь задач
- **Celery Beat** - Периодические задачи

### Аутентификация
- **python-jose** - JWT токены
- **passlib** - Хеширование паролей
- **authlib** - OAuth интеграция

### Интеграции
- **GigaChat API**
- **DaData API**
- **YooKassa API**
- **httpx** - Асинхронный HTTP-клиент

### DevOps
- **Docker** & **Docker Compose**
- **uv** - Управление зависимостями

---

## 🚀 Быстрый старт

### Предварительные требования
- Docker и Docker Compose
- Node.js 16+ (для разработки frontend)
- (Опционально) Python 3.13+ и [uv](https://github.com/astral-sh/uv) для локальной разработки backend

### Вариант 1: Docker (рекомендуется для бэкенда)

1.  **Клонируйте репозиторий**
    ```bash
    git clone <repository-url>
    cd fur-shop
    ```

2.  **Создайте .env файл для backend**
    ```bash
    cp .env.example .env
    ```

3.  **Настройте переменные окружения**
    Отредактируйте `.env` и установите минимальные настройки:
    ```bash
    SECRET_KEY=$(openssl rand -hex 32)  # Или любая случайная строка
    ```
    *`DATABASE_URL` и `REDIS_URL` уже настроены для работы внутри Docker.*

4.  **Запустите backend**
    ```bash
    docker-compose up -d
    ```

5.  **Запустите frontend**
    ```bash
    cd frontend
    npm install
    npm run dev
    ```

6.  **Приложение готово! 🎉**
    -   Frontend: http://localhost:3000
    -   Backend API: http://localhost:8000
    -   Swagger UI: http://localhost:8000/api/docs
    -   ReDoc: http://localhost:8000/api/redoc

**Тестовые учетные данные:**
-   Email: `test@example.com` / Пароль: `testpassword123`
-   Email: `admin@furshop.ru` / Пароль: `admin123456` (администратор)

### Вариант 2: Локальная разработка (Backend)

1.  **Запустите PostgreSQL и Redis в Docker**
    ```bash
    docker-compose up db redis -d
    ```

2.  **Установите uv**
    ```bash
    curl -LsSf https://astral.sh/uv/install.sh | sh
    ```
    
3.  **Создайте виртуальное окружение и установите зависимости**
    ```bash
    uv venv
    source .venv/bin/activate  # Windows: .venv\Scripts\activate
    uv sync
    ```

4.  **Настройте `.env`**
    Отредактируйте `DATABASE_URL` для подключения к `localhost`.
    ```env
    DATABASE_URL=postgresql+asyncpg://fur_shop:fur_shop_pass@localhost:5432/fur_shop_db
    ```

5.  **Примените миграции**
    ```bash
    uv run alembic upgrade head
    ```

6.  **Запустите FastAPI приложение**
    ```bash
    uv run uvicorn app.main:app --reload --port 8000
    ```

7.  **Запустите Celery Worker** (в отдельном терминале)
    ```bash
    uv run celery -A app.infrastructure.celery_app worker --loglevel=info
    ```

---

## 📚 Документация API

### Swagger UI
После запуска откройте: http://localhost:8000/api/docs

### Основные эндпоинты

#### Аутентификация
```
POST   /api/v1/auth/register        - Регистрация
POST   /api/v1/auth/login           - Вход (получение токена)
GET    /api/v1/auth/me              - Текущий пользователь
GET    /api/v1/auth/vk              - OAuth через VK
GET    /api/v1/auth/yandex          - OAuth через Yandex
```

#### Категории
```
GET    /api/v1/categories           - Список категорий (иерархия)
```

#### Товары
```
POST   /api/v1/products             - Список товаров (с фильтрами)
GET    /api/v1/products/{id}        - Товар по ID
GET    /api/v1/products/{id}/recommendations - Рекомендации
```

#### Корзина
```
GET    /api/v1/cart                 - Получить корзину
POST   /api/v1/cart                 - Добавить товар
PUT    /api/v1/cart/{product_id}    - Изменить количество
DELETE /api/v1/cart/{product_id}    - Удалить товар
DELETE /api/v1/cart                 - Очистить корзину
```

#### Заказы
```
POST   /api/v1/orders               - Создать заказ
GET    /api/v1/orders               - История заказов
```

#### Интеграции
```
GET    /api/v1/integrations/address/suggest  - Подсказки адресов (DaData)
POST   /api/v1/integrations/assistant        - AI-ассистент
POST   /api/v1/integrations/generate-description - Генерация описания товара
```
---

## ⚙️ Конфигурация

### Переменные окружения

| Переменная | Описание | Обязательна |
|------------|----------|-------------|
| `SECRET_KEY` | Ключ для JWT | ✅ |
| `DATABASE_URL` | URL PostgreSQL | ✅ |
| `REDIS_URL` | URL Redis | ✅ |
| `GIGACHAT_AUTHORIZATION_KEY` | Ключ GigaChat | ❌ (для AI) |
| `DADATA_API_KEY` | DaData токен | ❌ |
| `VK_CLIENT_ID` | VK OAuth | ❌ |
| `YANDEX_CLIENT_ID`| Yandex OAuth | ❌ |
| `YOOKASSA_SHOP_ID`| YooKassa ID | ❌ |
| `SMTP_USER` | Email для отправки | ❌ |

Полный список см. в `.env.example`

---

## 👨‍💻 Разработка

### Структура БД
```sql
users              -- Пользователи
categories         -- Иерархические категории
products           -- Товары
product_characteristics  -- Характеристики товаров
product_images     -- Изображения товаров
carts              -- Корзины пользователей
cart_items         -- Товары в корзинах
orders             -- Заказы
order_items        -- Товары в заказах
recommendation_logs -- Логи рекомендаций
product_views      -- Просмотры товаров
```

### Миграции (Alembic)

Проект использует Alembic для управления схемой БД.

**Создание новой миграции:**
```bash
uv run alembic revision --autogenerate -m "Add new column"
```

**Применение миграций:**
```bash
uv run alembic upgrade head
```

**Откат миграции:**
```bash
uv run alembic downgrade -1
```

### Seed данные

Seed данные автоматически загружаются при применении миграций:
- 12 категорий (с иерархией)
- ~100 товаров в разных категориях
- 2 тестовых пользователя

Для пересоздания базы данных с нуля:
```bash
# Внимание! Это удалит все данные
docker-compose down -v
docker-compose up -d
```
При следующем запуске `api` сервиса миграции применятся автоматически.

---

## ✅ Что реализовано
- ✅ **Alembic миграции** - Управление схемой БД + seed данные
- ✅ **Docker** - Полная контейнеризация бэкенда
- ✅ **Redis кеширование** - Оптимизация производительности
- ✅ **Celery задачи** - Email уведомления, фоновые задачи
- ✅ **JWT аутентификация** - Secure токены
- ✅ **OAuth интеграция** - VK, Yandex
- ✅ **AI рекомендации** - 4 стратегии (content, collaborative, LLM, hybrid)
- ✅ **Payment integration** - YooKassa
- ✅ **SMTP email** - Уведомления о заказах
- ✅ **DaData** - Подсказки адресов
- ✅ **Swagger UI** - Автодокументация API

---

## Тесты
Покрыты основные методы бизнес-логики тестами

Для запуска:
 - **Для начала необходимо запустить все сервисы приложения**
    ``` bash
    docker compose up --build
    ```
 - **установить необходимые зависимости**
    ``` bash
    uv pip install -e .[dev]
    ```
 - **в корне проекта выполнить команду для запуска всех тестов**
    ``` bash
    uv run pytest
    ```

## 📄 Лицензия

Этот проект создан как тестовое задание.