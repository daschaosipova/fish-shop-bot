# Telegram-бот для магазина морепродуктов

Чат-бот для продажи морепродуктов. Работает с каталогом и корзиной через
внешний API Strapi и хранит состояния пользователей в Redis. Позволяет
просматривать товары с фото и описаниями, добавлять и удалять позиции в
корзине и оставлять email для оформления заказа через inline-кнопки.

---

### Что понадобится

- **Python 3.12**
- Запущенный **Redis** (локально или на удалённом хосте)
- Запущенный **Strapi** с типами `products`, `customers`, `carts`, `cart-items`
  и API-токеном. Strapi — отдельный сервис, его код в этом репозитории не
  входит.

---

### Как установить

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

3. Запустите Redis, например через Docker:
   ```bash
   docker run -d -p 6379:6379 --name fish-redis redis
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

- `TELEGRAM_TOKEN` — токен бота от [@BotFather](https://t.me/BotFather).
- `STRAPI_URL` — адрес запущенного Strapi (может быть на удалённом хосте).
- `STRAPI_TOKEN` — API-токен Strapi с правами `find`, `findOne`, `create`,
  `update`, `delete` для `product`, `customer`, `cart` и `cart-item`.
- `DATABASE_HOST`, `DATABASE_PORT`, `DATABASE_PASSWORD` — подключение к Redis;
  пароль можно оставить пустым, если Redis запущен без пароля.

---

### Как запустить

Убедитесь, что Redis и Strapi доступны, файл `.env` создан по образцу
`.env.example`, а виртуальное окружение активировано
(`source venv/bin/activate` или `.\venv\Scripts\activate`). Из корневой папки
проекта запустите бота:

```bash
python main.py
```

---

### Цель проекта

Код написан в образовательных целях для онлайн-интенсива [Девман](https://dvmn.org).
