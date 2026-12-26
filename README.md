# Telegram-бот для магазина морепродуктов

Чат-бот для продажи морепродуктов с интеграцией в Strapi CMS и хранением состояний пользователей в Redis. Позволяет просматривать каталог с фото и описаниями, управлять корзиной (добавлять и удалять позиции) и оставлять контакты для оформления заказа через inline-кнопки.

---

### Как установить

Для работы рекомендуется **Python 3.12**, для Strapi — **Node.js 16–20**.

1. Скачайте код проекта и перейдите в папку с ним:
   ```bash
   git clone https://github.com/daschaosipova/fish-shop-bot.git
   cd fish-shop-bot
   ```

2. Создайте виртуальное окружение и установите зависимости:
   ```bash
   python3.12 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```
   Для Windows:
   ```powershell
   py -3.12 -m venv venv
   .\venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. Запустите **Redis** (локально или через Docker) и **Strapi CMS** из папки `my-shop`:

   Redis через Docker:
   ```bash
   docker run -d -p 6379:6379 --name fish-redis redis
   ```

   Strapi:
   ```bash
   cd my-shop
   npm install
   npm run develop
   ```

   Для запуска бота откройте отдельный терминал и, если вы всё ещё в
   `my-shop`, вернитесь в корень проекта:
   ```bash
   cd ..
   ```

---

### Переменные окружения

Создайте в корне проекта файл `.env` по образцу `.env.example`:

```env
TELEGRAM_TOKEN=ваш_токен_телеграм_бота
STRAPI_URL=http://localhost:1337
STRAPI_TOKEN=ваш_api_токен_из_strapi
DATABASE_HOST=localhost
DATABASE_PORT=6379
DATABASE_PASSWORD=
```

`DATABASE_PASSWORD` можно оставить пустым, если локальный Redis запущен без пароля.

---

### Модели Strapi и права API-токена

Схемы моделей находятся в `my-shop/src/api/`:

- **Product** (`products`): `title`, `description`, `picture` (media),
  `price` (decimal), связь `oneToMany` с `cart-items`.
- **Customer** (`customers`): `telegram_id`, `email`, связь `oneToOne` с `cart`.
- **Cart** (`carts`): связи `oneToOne` с `customer` и `oneToMany`
  с `cart-items`.
- **Cart item** (`cart-items`): `weight` (float), связи `manyToOne`
  с `cart` и `product`.

В Strapi создайте API-токен (Settings → API Tokens) с правами `find`,
`findOne`, `create`, `update`, `delete` для `product`, `customer`, `cart` и
`cart-item` (или токен типа Full access) и запишите его в `STRAPI_TOKEN`.
Картинки из `/uploads` отдаются публично middleware `strapi::public`.
Товары нужно опубликовать в Content Manager: для моделей включён
`draftAndPublish`.

---

### Как запустить

Убедитесь, что Strapi и Redis запущены, файл `.env` создан по образцу
`.env.example` и виртуальное окружение активировано
(`source venv/bin/activate` или `.\venv\Scripts\activate`). Затем в отдельном
терминале из корневой папки проекта стартуйте бота:

```bash
python main.py
```

---

### Цель проекта

Код написан в образовательных целях для онлайн-интенсива [Девман](https://dvmn.org).
