from io import BytesIO

import requests


def get_products(strapi_url, strapi_token):
    url = f'{strapi_url}/api/products'
    headers = {'Authorization': f'Bearer {strapi_token}'}
    response = requests.get(url, headers=headers)
    response.raise_for_status()
    return response.json()['data']


def get_product_by_id(strapi_url, strapi_token, product_id):
    url = f'{strapi_url}/api/products/{product_id}'
    headers = {'Authorization': f'Bearer {strapi_token}'}
    params = {'populate': 'picture'}
    response = requests.get(url, headers=headers, params=params)
    response.raise_for_status()
    return response.json()['data']


def get_product_image(strapi_url, picture_url):
    response = requests.get(f'{strapi_url}{picture_url}')
    response.raise_for_status()
    return BytesIO(response.content)


def get_or_create_customer(strapi_url, strapi_token, telegram_id):
    url = f'{strapi_url}/api/customers'
    headers = {'Authorization': f'Bearer {strapi_token}'}
    params = {'filters[telegram_id][$eq]': str(telegram_id)}

    response = requests.get(url, headers=headers, params=params)
    response.raise_for_status()
    customers = response.json()['data']
    if customers:
        return customers[0]

    payload = {
        'data': {
            'telegram_id': str(telegram_id),
        }
    }
    create_response = requests.post(url, headers=headers, json=payload)
    create_response.raise_for_status()
    return create_response.json()['data']


def get_or_create_cart(strapi_url, strapi_token, telegram_id):
    customer = get_or_create_customer(strapi_url, strapi_token, telegram_id)
    url = f'{strapi_url}/api/carts'
    headers = {'Authorization': f'Bearer {strapi_token}'}
    params = {
        'filters[customer][id][$eq]': customer['id'],
        'populate[cart_items][populate][0]': 'product',
    }

    response = requests.get(url, headers=headers, params=params)
    response.raise_for_status()
    carts = response.json()['data']
    if carts:
        return carts[0]

    payload = {
        'data': {
            'customer': int(customer['id']),
        }
    }
    create_response = requests.post(url, headers=headers, json=payload)
    create_response.raise_for_status()
    return create_response.json()['data']


def add_product_to_cart(
    strapi_url, strapi_token, cart_id, product_id, weight=1.0
):
    url = f'{strapi_url}/api/cart-items'
    headers = {'Authorization': f'Bearer {strapi_token}'}
    params = {
        'filters[cart][id][$eq]': cart_id,
        'filters[product][id][$eq]': product_id,
    }

    response = requests.get(url, headers=headers, params=params)
    response.raise_for_status()
    existing_items = response.json()['data']

    if existing_items:
        item = existing_items[0]
        current_weight = item['attributes']['weight']
        item_id = item['id']
        payload = {
            'data': {
                'weight': current_weight + weight,
            }
        }
        update_response = requests.put(
            f'{url}/{item_id}', headers=headers, json=payload
        )
        update_response.raise_for_status()
        return update_response.json()['data']

    payload = {
        'data': {
            'weight': weight,
            'product': int(product_id),
            'cart': int(cart_id),
        }
    }
    create_response = requests.post(url, headers=headers, json=payload)
    create_response.raise_for_status()
    return create_response.json()['data']


def remove_item_from_cart(strapi_url, strapi_token, item_id):
    url = f'{strapi_url}/api/cart-items/{item_id}'
    headers = {'Authorization': f'Bearer {strapi_token}'}
    response = requests.delete(url, headers=headers)
    response.raise_for_status()
    return response.json()['data']


def update_customer_email(strapi_url, strapi_token, telegram_id, email):
    customer = get_or_create_customer(strapi_url, strapi_token, telegram_id)
    customer_id = customer['id']
    url = f'{strapi_url}/api/customers/{customer_id}'
    headers = {'Authorization': f'Bearer {strapi_token}'}
    payload = {
        'data': {
            'email': email,
        }
    }
    update_response = requests.put(url, headers=headers, json=payload)
    update_response.raise_for_status()
    return update_response.json()['data']
