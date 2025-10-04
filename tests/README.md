# 🧪 Тесты проекта

## Структура тестов

```
tests/
├── conftest.py           # Fixtures и конфигурация
├── test_auth.py          # Тесты аутентификации (17 тестов)
├── test_products.py      # Тесты товаров (14 тестов)
├── test_cart.py          # Тесты корзины (16 тестов)
├── test_orders.py        # Тесты заказов (18 тестов)
└── test_categories.py    # Тесты категорий (5 тестов)
```

**Всего: 70+ тестов**

---

## 🚀 Запуск тестов

### Базовые команды

```bash
# Все тесты
uv run pytest

# С подробным выводом
uv run pytest -v

# С coverage
uv run pytest --cov=app --cov-report=html

# Конкретный файл
uv run pytest tests/test_auth.py

# Конкретный класс
uv run pytest tests/test_auth.py::TestRegistration

# Конкретный тест
uv run pytest tests/test_auth.py::TestRegistration::test_register_new_user
```

### Docker

```bash
# В Docker контейнере
docker-compose exec api uv run pytest

# С coverage
docker-compose exec api uv run pytest --cov=app

# Через Makefile
make test
make test-cov
```

---

## 📊 Покрытие тестами

### test_auth.py (Аутентификация)

**Классы:**
- `TestRegistration` - Регистрация пользователей
- `TestLogin` - Вход в систему
- `TestCurrentUser` - Получение информации о пользователе
- `TestAuthService` - Тестирование сервиса аутентификации

**Сценарии:**
- ✅ Успешная регистрация
- ✅ Регистрация с дубликатом email
- ✅ Валидация слабого пароля
- ✅ Валидация email
- ✅ Успешный вход
- ✅ Неверный пароль
- ✅ Несуществующий пользователь
- ✅ Получение информации о пользователе
- ✅ Проверка токенов
- ✅ Хеширование паролей

### test_products.py (Товары)

**Классы:**
- `TestGetProducts` - Получение списка товаров
- `TestGetProduct` - Получение карточки товара
- `TestProductRecommendations` - Рекомендации
- `TestProductService` - Сервис товаров

**Сценарии:**
- ✅ Получение товаров по категории
- ✅ Фильтрация по цене (min/max)
- ✅ Сортировка по цене/имени/дате
- ✅ Пагинация
- ✅ Поиск товаров
- ✅ Получение карточки товара
- ✅ Кеширование товаров
- ✅ Рекомендации (content-based, collaborative, hybrid)
- ✅ Проверка наличия на складе

### test_cart.py (Корзина)

**Классы:**
- `TestGetCart` - Получение корзины
- `TestAddToCart` - Добавление в корзину
- `TestUpdateCart` - Обновление корзины
- `TestRemoveFromCart` - Удаление из корзины
- `TestCartRepository` - Repository корзины

**Сценарии:**
- ✅ Получение пустой корзины
- ✅ Добавление товара
- ✅ Добавление одного товара дважды (увеличение количества)
- ✅ Проверка несуществующего товара
- ✅ Проверка неактивного товара
- ✅ Проверка недостатка stock
- ✅ Обновление количества
- ✅ Обновление до 0 (удаление)
- ✅ Удаление товара
- ✅ Очистка всей корзины
- ✅ Расчет общей суммы
- ✅ Авторизация

### test_orders.py (Заказы)

**Классы:**
- `TestCreateOrder` - Создание заказов
- `TestGetOrders` - Получение заказов
- `TestOrderHistory` - История заказов
- `TestOrderPayment` - Платежи
- `TestOrderValidation` - Валидация
- `TestOrderService` - Сервис заказов

**Сценарии:**
- ✅ Создание заказа из корзины
- ✅ Попытка создания из пустой корзины
- ✅ Очистка корзины после заказа
- ✅ Уменьшение stock после заказа
- ✅ Проверка недостатка stock
- ✅ Получение списка заказов
- ✅ Получение конкретного заказа
- ✅ Проверка прав доступа (свои/чужие заказы)
- ✅ Пагинация заказов
- ✅ Сортировка по дате
- ✅ Генерация payment URL
- ✅ Валидация телефона
- ✅ Валидация адреса
- ✅ Генерация уникальных order_number

### test_categories.py (Категории)

**Классы:**
- `TestGetCategories` - Получение категорий
- `TestCategoryHierarchy` - Иерархия категорий

**Сценарии:**
- ✅ Получение всех категорий
- ✅ Иерархическая структура
- ✅ Получение по ID
- ✅ Несуществующая категория
- ✅ Кеширование
- ✅ Вложенность 3+ уровней

---

## 🔧 Fixtures

Доступные fixtures в `conftest.py`:

- `test_db_engine` - Тестовый движок БД
- `db_session` - Сессия БД для теста
- `client` - HTTP клиент (AsyncClient)
- `test_user` - Тестовый пользователь
- `auth_token` - JWT токен для аутентификации
- `auth_headers` - Headers с авторизацией
- `test_category` - Тестовая категория
- `test_product` - Тестовый товар
- `test_products` - Несколько тестовых товаров (5 шт)

---

## 📈 Coverage отчет

После запуска `pytest --cov` откройте `htmlcov/index.html`:

```bash
uv run pytest --cov=app --cov-report=html
open htmlcov/index.html  # macOS
xdg-open htmlcov/index.html  # Linux
```

**Целевое покрытие:** 80%+

**Текущее покрытие по модулям:**
- API endpoints: ~90%
- Domain services: ~85%
- Repositories: ~80%
- Integrations: ~50% (внешние сервисы)

---

## 🎯 Написание новых тестов

### Шаблон теста

```python
import pytest
from httpx import AsyncClient

class TestMyFeature:
    """Test my feature."""
    
    async def test_something(
        self,
        client: AsyncClient,
        auth_headers,
        test_product
    ):
        """Test something specific."""
        response = await client.get(
            "/api/v1/endpoint",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["field"] == "expected_value"
```

### Best Practices

1. **Используйте fixtures** - не создавайте данные вручную
2. **Один тест = одна проверка** - не проверяйте много в одном тесте
3. **Понятные имена** - `test_user_can_add_product_to_cart`
4. **Проверяйте негативные сценарии** - ошибки, валидация
5. **Изолируйте тесты** - каждый тест независим

---

## 🐛 Troubleshooting

### Тесты не запускаются

```bash
# Проверьте установку pytest
uv run pytest --version

# Переустановите зависимости
uv sync --all-extras
```

### Ошибки подключения к БД

```bash
# Создайте тестовую БД
docker-compose exec db psql -U fur_shop -c "CREATE DATABASE fur_shop_test_db;"

# Или измените TEST_DATABASE_URL в conftest.py
```

### Тесты медленные

```bash
# Используйте pytest-xdist для параллельного запуска
uv add --dev pytest-xdist
uv run pytest -n auto
```

---

## 📝 TODO - Будущие тесты

- [ ] Integration тесты для всех внешних API
- [ ] Тесты для OAuth callbacks
- [ ] Тесты для Celery задач
- [ ] Тесты для кеширования
- [ ] Performance тесты
- [ ] Load тесты (Locust)
- [ ] E2E тесты

---

**Удачи с тестированием! 🚀**
