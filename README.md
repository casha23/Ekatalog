# Price Tracker API

REST API сервіс для відстеження динаміки цін на товари з різних інтернет-магазинів.

## Технології

- **Django 5** + **Django REST Framework**
- **PostgreSQL** — база даних
- **Celery** + **Redis** — фонові завдання та черги
- **JWT** — автентифікація
- **NBU API** — курси валют

---

## Встановлення та запуск

### 1. Клонувати репозиторій та створити віртуальне середовище

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Налаштувати змінні середовища

```bash
cp .env.example .env
```

Відредагувати `.env`:

```env
DEBUG=True
SECRET_KEY=your-secret-key-change-this-in-production
DATABASE_URL=postgres://postgres:postgres@localhost:5432/price_tracker
REDIS_URL=redis://localhost:6379/0

EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=noreply@price-tracker.com

ALLOWED_HOSTS=localhost,127.0.0.1
```

### 3. Створити базу даних

```bash
psql -U postgres -c "CREATE DATABASE price_tracker;"
```

### 4. Застосувати міграції

```bash
python manage.py makemigrations users shops products currencies alerts
python manage.py migrate
```

### 5. Створити суперкористувача

```bash
python manage.py createsuperuser
```

### 6. Завантажити початкові дані

```bash
# Заповнити магазини та отримати товари з обох API
python manage.py populate_shops

# Отримати поточні курси валют з НБУ
python manage.py fetch_currency_rates
```

### 7. Запустити сервер

```bash
python manage.py runserver
```

### 8. Запустити Celery (в окремих терміналах)

```bash
# Worker
celery -A config worker -l info

# Beat (планувальник)
celery -A config beat -l info --scheduler django_celery_beat.schedulers:DatabaseScheduler
```

---

## Запуск через Docker

```bash
docker-compose up -d
docker-compose exec web python manage.py migrate
docker-compose exec web python manage.py createsuperuser
docker-compose exec web python manage.py populate_shops
docker-compose exec web python manage.py fetch_currency_rates
```

---

## Management команди

| Команда | Опис |
|---------|------|
| `python manage.py populate_shops` | Створює магазини та завантажує товари з DummyJSON і FakeStore API |
| `python manage.py fetch_currency_rates` | Завантажує поточні курси валют з API НБУ |

---

## Автентифікація

API використовує JWT токени.

### Отримати токен

```
POST /api/token/
```

```json
{
  "email": "user@example.com",
  "password": "yourpassword"
}
```

Відповідь:
```json
{
  "access": "eyJ...",
  "refresh": "eyJ..."
}
```

### Оновити токен

```
POST /api/token/refresh/
```

```json
{
  "refresh": "eyJ..."
}
```

### Використання токена

Додавати заголовок до захищених запитів:

```
Authorization: Bearer eyJ...
```

---

## API Ендпоінти

### Параметр `currency`

Більшість ендпоінтів приймають необов'язковий параметр `?currency=CODE`.

Підтримувані коди: `USD` (за замовчуванням), `UAH`, `EUR`, `GBP` та будь-яка інша валюта з бази НБУ.

---

### Товари

#### Список товарів

```
GET /api/products/
```

**Query параметри:**

| Параметр | Тип | За замовчуванням | Опис |
|----------|-----|-----------------|------|
| `currency` | string | `USD` | Валюта цін (`USD`, `UAH`, `EUR`, ...) |
| `sort_by` | string | `name` | Сортування: `price`, `-price`, `trend`, `-trend`, `name`, `-name` |
| `name` | string | — | Фільтр за назвою (часткове співпадіння) |
| `page` | int | `1` | Номер сторінки |
| `page_size` | int | `20` | Кількість елементів на сторінці |

**Приклади:**

```
GET /api/products/?currency=UAH
GET /api/products/?sort_by=-price&currency=UAH
GET /api/products/?name=phone&currency=EUR
```

**Відповідь:**

```json
{
  "count": 150,
  "next": "http://localhost:8000/api/products/?page=2",
  "previous": null,
  "results": [
    {
      "id": 1,
      "name": "iPhone 9",
      "price_min": 549.99,
      "price_max": 599.99,
      "trend": "down",
      "currency": "USD"
    }
  ]
}
```

**Значення `trend`:**

| Значення | Опис |
|----------|------|
| `up` | Ціна зросла більш ніж на 1% відносно середньої за 30 днів |
| `down` | Ціна впала більш ніж на 1% відносно середньої за 30 днів |
| `stable` | Ціна змінилась менш ніж на 1% |
| `unknown` | Недостатньо даних |

---

#### Деталі товару

```
GET /api/products/{id}/
```

**Query параметри:**

| Параметр | Тип | За замовчуванням | Опис |
|----------|-----|-----------------|------|
| `currency` | string | `USD` | Валюта цін |

**Приклад:**

```
GET /api/products/1/?currency=UAH
```

**Відповідь:**

```json
{
  "id": 1,
  "name": "iPhone 9",
  "description": "An apple mobile which is nothing like apple",
  "price_min": 22757.09,
  "price_max": 24830.28,
  "currency": "UAH",
  "created_at": "2026-03-09T10:00:00Z"
}
```

---

#### Ціни по магазинах (на сьогодні)

```
GET /api/products/{id}/prices/
```

**Query параметри:**

| Параметр | Тип | За замовчуванням | Опис |
|----------|-----|-----------------|------|
| `currency` | string | `USD` | Валюта цін |

**Приклад:**

```
GET /api/products/1/prices/?currency=UAH
```

**Відповідь:**

```json
[
  {
    "shop_name": "DummyJSON",
    "shop_slug": "dummyjson",
    "price": 22757.09,
    "currency": "UAH"
  },
  {
    "shop_name": "Fake Store API",
    "shop_slug": "fakestoreapi",
    "price": 24830.28,
    "currency": "UAH"
  }
]
```

---

#### Історія цін (для графіку)

```
GET /api/products/{id}/history/
```

**Query параметри:**

| Параметр | Тип | За замовчуванням | Опис |
|----------|-----|-----------------|------|
| `currency` | string | `USD` | Валюта цін |

**Приклад:**

```
GET /api/products/1/history/?currency=UAH
```

**Відповідь:**

```json
{
  "currency": "UAH",
  "shops": [
    {
      "shop_name": "DummyJSON",
      "shop_slug": "dummyjson",
      "data": [
        {"date": "2026-02-01", "price": 22500.00},
        {"date": "2026-02-02", "price": 22750.00}
      ]
    }
  ],
  "average": [
    {"date": "2026-02-01", "price": 22500.00},
    {"date": "2026-02-02", "price": 22750.00}
  ]
}
```

---

#### Створити цінове сповіщення для товару

Надіслати email коли ціна опуститься нижче вказаної. **Потрібна авторизація.**

```
POST /api/products/{id}/alerts/
```

**Тіло запиту:**

```json
{
  "target_price": 500.00,
  "currency_code": "USD"
}
```

| Поле | Тип | Обов'язкове | Опис |
|------|-----|------------|------|
| `target_price` | decimal | Так | Цільова ціна — при падінні нижче цього значення прийде email |
| `currency_code` | string | Ні (USD) | Валюта цільової ціни |

**Відповідь `201 Created`:**

```json
{
  "id": 1,
  "product": 1,
  "product_name": "iPhone 9",
  "target_price": "500.00",
  "currency_code": "USD",
  "is_active": true,
  "created_at": "2026-03-09T10:00:00Z",
  "triggered_at": null
}
```

---

### Сповіщення

#### Список моїх сповіщень

**Потрібна авторизація.**

```
GET /api/alerts/
```

**Відповідь:**

```json
[
  {
    "id": 1,
    "product": 1,
    "product_name": "iPhone 9",
    "target_price": "500.00",
    "currency_code": "USD",
    "is_active": true,
    "created_at": "2026-03-09T10:00:00Z",
    "triggered_at": null
  }
]
```

#### Деактивувати сповіщення

**Потрібна авторизація.**

```
DELETE /api/alerts/{id}/
```

Відповідь: `204 No Content`

---

### Валюти

#### Список доступних валют

```
GET /api/currencies/
```

**Відповідь:**

```json
[
  {"currency_code": "EUR", "currency_name": "Євро"},
  {"currency_code": "GBP", "currency_name": "Фунт стерлінгів"},
  {"currency_code": "UAH", "currency_name": "Ukrainian Hryvnia"},
  {"currency_code": "USD", "currency_name": "Долар США"}
]
```

---

## Фонові завдання (Celery)

| Завдання | Розклад | Опис |
|---------|---------|------|
| `fetch_all_prices` | Кожну годину | Отримує актуальні ціни з DummyJSON та FakeStore API |
| `fetch_currency_rates` | Щодня | Отримує курси валют з API НБУ |
| `check_price_alerts` | Кожну годину | Перевіряє сповіщення та надсилає email при спрацюванні |

---

## Зовнішні API

| API | URL | Опис |
|-----|-----|------|
| DummyJSON | `https://dummyjson.com/products` | Товари та ціни |
| Fake Store | `https://fakestoreapi.com/products` | Товари та ціни |
| НБУ | `https://bank.gov.ua/NBUStatService/v1/statdirectory/exchange?json` | Курси валют України |

---

## Admin панель

Доступна за адресою `/admin/` після створення суперкористувача.
