from telegram import InlineKeyboardButton, InlineKeyboardMarkup


def get_menu_keyboard(products):
    keyboard = [
        [
            InlineKeyboardButton(
                product['attributes']['title'],
                callback_data=str(product['id']),
            )
        ]
        for product in products
    ]
    keyboard.append(
        [InlineKeyboardButton('Моя корзина', callback_data='cart')]
    )
    return InlineKeyboardMarkup(keyboard)


def get_product_keyboard(product_id):
    keyboard = [
        [
            InlineKeyboardButton(
                'Добавить в корзину', callback_data=f'add_{product_id}'
            )
        ],
        [InlineKeyboardButton('Моя корзина', callback_data='cart')],
        [InlineKeyboardButton('Назад', callback_data='back')],
    ]
    return InlineKeyboardMarkup(keyboard)


def get_cart_keyboard(cart_items):
    keyboard = []
    for item in cart_items:
        product_data = item['attributes'].get('product', {}).get('data')
        if not product_data:
            continue
        title = product_data['attributes']['title']
        item_id = item['id']
        keyboard.append(
            [
                InlineKeyboardButton(
                    f'Убрать {title}', callback_data=f'remove_{item_id}'
                )
            ]
        )

    if cart_items:
        keyboard.append(
            [InlineKeyboardButton('Оплатить', callback_data='pay')]
        )

    keyboard.append([InlineKeyboardButton('В меню', callback_data='menu')])
    return InlineKeyboardMarkup(keyboard)
