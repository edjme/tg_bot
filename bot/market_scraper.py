# def get_test_products():
#     return [
#         {
#             "title": "Куртка осенняя мужская",
#             "price": 5990,
#             "image_url": "https://avatars.mds.yandex.net/get-mpic/1234567/img_id12345/orig",
#             "market_url": "https://market.yandex.ru/product--kurtka/123456",
#         },
#         {
#             "title": "Свитшот оверсайз",
#             "price": 3490,
#             "image_url": "https://avatars.mds.yandex.net/get-mpic/7654321/img_id54321/orig",
#             "market_url": "https://market.yandex.ru/product--svitshot/654321",
#         },
#     ]

# bot/market_scraper.py
def get_test_products():
    # picsum.photos гарантированно отдает картинку
    return [
        {
            "title": "Куртка осенняя мужская",
            "price": 5990,
            "image_url": "https://picsum.photos/seed/style1/900/1200",
            "market_url": "https://market.yandex.ru/product--kurtka/123456",
        },
        {
            "title": "Свитшот оверсайз",
            "price": 3490,
            "image_url": "https://picsum.photos/seed/style2/900/1200",
            "market_url": "https://market.yandex.ru/product--svitshot/654321",
        },
        {
            "title": "Плащ тренч",
            "price": 8990,
            "image_url": "https://picsum.photos/seed/style3/900/1200",
            "market_url": "https://market.yandex.ru/product--plasch/777777",
        },
    ]
