import logging
import os
from functools import partial

import redis
from dotenv import load_dotenv
from telegram.ext import (
    CallbackQueryHandler,
    CommandHandler,
    Filters,
    MessageHandler,
    Updater,
)

from keyboards import (
    get_cart_keyboard,
    get_menu_keyboard,
    get_product_keyboard,
)
from strapi_api import (
    add_product_to_cart,
    get_or_create_cart,
    get_product_by_id,
    get_product_image,
    get_products,
    remove_item_from_cart,
    update_customer_email,
)

logger = logging.getLogger(__name__)


def format_cart_message(cart_items):
    if not cart_items:
        return 'Ваша корзина пока пуста.'

    lines = ['*Ваша корзина:*\n']
    total_price = 0

    for item in cart_items:
        weight = item['attributes']['weight']
        product_data = item['attributes'].get('product', {}).get('data')
        if not product_data:
            continue
        title = product_data['attributes']['title']
        price = product_data['attributes']['price']
        item_total = price * weight
        total_price += item_total
        lines.append(
            f'• {title} — {weight} кг × {price} руб. = {item_total:.2f} руб.'
        )

    lines.append(f'\n*Итого к оплате:* {total_price:.2f} руб.')
    return '\n'.join(lines)


def send_cart(update, context):
    query = update.callback_query
    chat_id = query.message.chat_id
    strapi_url = context.bot_data['strapi_url']
    strapi_token = context.bot_data['strapi_token']

    cart = get_or_create_cart(strapi_url, strapi_token, chat_id)
    cart_items = (
        cart.get('attributes', {}).get('cart_items', {}).get('data', [])
    )
    cart_text = format_cart_message(cart_items)

    context.bot.send_message(
        chat_id=chat_id,
        text=cart_text,
        parse_mode='Markdown',
        reply_markup=get_cart_keyboard(cart_items),
    )
    context.bot.delete_message(
        chat_id=chat_id, message_id=query.message.message_id
    )
    return 'HANDLE_CART'


def start(update, context):
    strapi_url = context.bot_data['strapi_url']
    strapi_token = context.bot_data['strapi_token']
    products = get_products(strapi_url, strapi_token)
    reply_markup = get_menu_keyboard(products)

    if update.message:
        update.message.reply_text('Выберите товар:', reply_markup=reply_markup)
    elif update.callback_query:
        update.callback_query.message.reply_text(
            'Выберите товар:', reply_markup=reply_markup
        )

    return 'HANDLE_MENU'


def handle_menu(update, context):
    query = update.callback_query
    if not query:
        update.message.reply_text(
            'Пожалуйста, выберите товар с помощью кнопок выше '
            'или нажмите /start.'
        )
        return 'HANDLE_MENU'

    query.answer()
    if query.data == 'cart':
        return send_cart(update, context)

    product_id = query.data
    chat_id = query.message.chat_id
    strapi_url = context.bot_data['strapi_url']
    strapi_token = context.bot_data['strapi_token']

    product = get_product_by_id(strapi_url, strapi_token, product_id)
    attributes = product['attributes']
    title = attributes['title']
    price = attributes['price']
    description = attributes['description']
    caption = f'{title}\n\nЦена: {price} руб. за кг\n\n{description}'
    reply_markup = get_product_keyboard(product_id)

    picture_data = attributes.get('picture', {}).get('data')
    if picture_data:
        picture_url = picture_data['attributes']['url']
        image_bytes = get_product_image(strapi_url, picture_url)
        context.bot.send_photo(
            chat_id=chat_id,
            photo=image_bytes,
            caption=caption,
            reply_markup=reply_markup,
        )
    else:
        context.bot.send_message(
            chat_id=chat_id,
            text=caption,
            reply_markup=reply_markup,
        )

    context.bot.delete_message(
        chat_id=chat_id, message_id=query.message.message_id
    )
    return 'HANDLE_DESCRIPTION'


def handle_description(update, context):
    query = update.callback_query
    if not query:
        update.message.reply_text('Воспользуйтесь кнопками под товаром.')
        return 'HANDLE_DESCRIPTION'

    chat_id = query.message.chat_id
    strapi_url = context.bot_data['strapi_url']
    strapi_token = context.bot_data['strapi_token']

    if query.data == 'back':
        query.answer()
        context.bot.delete_message(
            chat_id=chat_id, message_id=query.message.message_id
        )
        return start(update, context)

    if query.data == 'cart':
        query.answer()
        return send_cart(update, context)

    if query.data.startswith('add_'):
        _, product_id = query.data.split('_')
        cart = get_or_create_cart(strapi_url, strapi_token, chat_id)
        add_product_to_cart(
            strapi_url, strapi_token, cart['id'], product_id, weight=1.0
        )
        query.answer('Товар добавлен в корзину! (+1 кг)', show_alert=True)
        return 'HANDLE_DESCRIPTION'

    query.answer()
    return 'HANDLE_DESCRIPTION'


def handle_cart(update, context):
    query = update.callback_query
    if not query:
        update.message.reply_text('Воспользуйтесь кнопками под корзиной.')
        return 'HANDLE_CART'

    chat_id = query.message.chat_id
    strapi_url = context.bot_data['strapi_url']
    strapi_token = context.bot_data['strapi_token']

    if query.data == 'menu':
        query.answer()
        context.bot.delete_message(
            chat_id=chat_id, message_id=query.message.message_id
        )
        return start(update, context)

    if query.data == 'pay':
        query.answer()
        context.bot.delete_message(
            chat_id=chat_id, message_id=query.message.message_id
        )
        context.bot.send_message(
            chat_id=chat_id,
            text=(
                'Пожалуйста, укажите вашу электронную почту, чтобы '
                'менеджер мог связаться с вами для оформления заказа:'
            ),
        )
        return 'WAITING_EMAIL'

    if query.data.startswith('remove_'):
        _, item_id = query.data.split('_')
        remove_item_from_cart(strapi_url, strapi_token, item_id)
        query.answer('Товар удалён из корзины')
        return send_cart(update, context)

    query.answer()
    return 'HANDLE_CART'


def handle_email(update, context):
    if not update.message:
        return 'WAITING_EMAIL'

    user_email = update.message.text.strip()
    if '@' not in user_email or '.' not in user_email:
        update.message.reply_text(
            'Похоже, это не похоже на почту. Пожалуйста, введите '
            'корректный email (например, name@mail.ru):'
        )
        return 'WAITING_EMAIL'

    chat_id = update.message.chat_id
    strapi_url = context.bot_data['strapi_url']
    strapi_token = context.bot_data['strapi_token']

    customer = update_customer_email(
        strapi_url, strapi_token, chat_id, user_email
    )
    logger.info('Клиент сохранён в Strapi: %s', customer)

    update.message.reply_text(
        f'Спасибо! Вы указали почту: {user_email}\n'
        'Ваш заказ передан менеджеру, скоро мы свяжемся с вами!'
    )
    return start(update, context)


STATES = {
    'START': start,
    'HANDLE_MENU': handle_menu,
    'HANDLE_DESCRIPTION': handle_description,
    'HANDLE_CART': handle_cart,
    'WAITING_EMAIL': handle_email,
}


def handle_users_reply(update, context, db):
    if update.message:
        user_reply = update.message.text
        chat_id = update.message.chat_id
    elif update.callback_query:
        user_reply = update.callback_query.data
        chat_id = update.callback_query.message.chat_id
    else:
        return

    if user_reply == '/start':
        user_state = 'START'
    else:
        raw_state = db.get(chat_id)
        user_state = raw_state.decode('utf-8') if raw_state else 'START'

    state_handler = STATES[user_state]
    try:
        next_state = state_handler(update, context)
        db.set(chat_id, next_state)
    except Exception:
        logger.exception(
            'Ошибка при обработке обновления для chat_id=%s в состоянии %s',
            chat_id,
            user_state,
        )


def main():
    logging.basicConfig(
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        level=logging.INFO,
    )
    load_dotenv()

    telegram_token = os.environ['TELEGRAM_TOKEN']
    strapi_url = os.getenv('STRAPI_URL', 'http://localhost:1337')
    strapi_token = os.environ['STRAPI_TOKEN']

    db = redis.Redis(
        host=os.getenv('DATABASE_HOST', 'localhost'),
        port=int(os.getenv('DATABASE_PORT', 6379)),
        password=os.getenv('DATABASE_PASSWORD') or None,
    )

    updater = Updater(telegram_token)
    dispatcher = updater.dispatcher
    dispatcher.bot_data['strapi_url'] = strapi_url
    dispatcher.bot_data['strapi_token'] = strapi_token

    reply_handler = partial(handle_users_reply, db=db)
    dispatcher.add_handler(CallbackQueryHandler(reply_handler))
    dispatcher.add_handler(MessageHandler(Filters.text, reply_handler))
    dispatcher.add_handler(CommandHandler('start', reply_handler))

    updater.start_polling()
    updater.idle()


if __name__ == '__main__':
    main()
