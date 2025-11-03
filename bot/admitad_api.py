# import requests
# from .config import ADMITAD_CLIENT_ID, ADMITAD_CLIENT_SECRET, ADMITAD_WEBSITE_ID, ADMITAD_MARKET_CAMPAIGN_ID

# def get_admitad_token():
#     resp = requests.post(
#         "https://api.admitad.com/token/",
#         data={"grant_type": "client_credentials", "client_id": ADMITAD_CLIENT_ID, "client_secret": ADMITAD_CLIENT_SECRET},
#     )
#     resp.raise_for_status()
#     return resp.json()["access_token"]

# def make_deeplink(token: str, target_url: str) -> str:
#     url = f"https://api.admitad.com/deeplink/{ADMITAD_WEBSITE_ID}/advcampaign/{ADMITAD_MARKET_CAMPAIGN_ID}/"
#     resp = requests.get(url, headers={"Authorization": f"Bearer {token}"}, params={"ulp": target_url})
#     resp.raise_for_status()
#     return resp.json()["results"][0]["deeplink"]

# bot/admitad_api.py

def get_admitad_token():
    # В демо-режиме токен не нужен
    return "demo"

def make_deeplink(token: str, target_url: str) -> str:
    # Возвращаем ту же ссылку, без партнёрского префикса
    return target_url
