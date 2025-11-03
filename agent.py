import os, requests

ADMITAD_CLIENT_ID = os.getenv("ADMITAD_CLIENT_ID")
ADMITAD_CLIENT_SECRET = os.getenv("ADMITAD_CLIENT_SECRET")
ADMITAD_WEBSITE_ID = os.getenv("ADMITAD_WEBSITE_ID")  # id рекламного места
YANDEX_MARKET_CAMPAIGN_ID = os.getenv("ADMITAD_MARKET_CAMPAIGN_ID")  # id программы Маркета

def get_admitad_token():
    resp = requests.post(
        "https://api.admitad.com/token/",
        data={"grant_type": "client_credentials", "client_id": ADMITAD_CLIENT_ID, "client_secret": ADMITAD_CLIENT_SECRET},
    )
    resp.raise_for_status()
    return resp.json()["access_token"]

def make_deeplink(token: str, target_url: str) -> str:
    url = f"https://api.admitad.com/deeplink/{ADMITAD_WEBSITE_ID}/advcampaign/{YANDEX_MARKET_CAMPAIGN_ID}/"
    resp = requests.get(url, headers={"Authorization": f"Bearer {token}"}, params={"ulp": target_url, "subid": "tg_daily"})
    resp.raise_for_status()
    return resp.json()["results"][0]["deeplink"]
