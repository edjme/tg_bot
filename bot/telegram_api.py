from __future__ import annotations

import os
from typing import Dict

import requests

from .config import TG_BOT_TOKEN, TG_CHANNEL
from .http_utils import get_bytes

API = f"https://api.telegram.org/bot{TG_BOT_TOKEN}" if TG_BOT_TOKEN else None


def post_to_telegram(item: Dict) -> Dict:
    if not TG_BOT_TOKEN or not TG_CHANNEL:
        raise RuntimeError("Telegram credentials are not configured")

    caption = (
        f"{item['title']}\nЦена: {item['price']} ₽\nСсылка: {item['affiliate_url']}"
    )
    image_src = item.get("image_url", "")
    if not image_src:
        raise ValueError("Item does not contain image_url")

    if image_src.startswith("http"):
        img_bytes = get_bytes(image_src, timeout=25)
    else:
        if not os.path.exists(image_src):
            raise FileNotFoundError(f"Image not found: {image_src}")
        with open(image_src, "rb") as fh:
            img_bytes = fh.read()

    resp = requests.post(
        f"{API}/sendPhoto",
        data={"chat_id": TG_CHANNEL, "caption": caption},
        files={"photo": ("image.jpg", img_bytes)},
        timeout=25,
    )
    resp.raise_for_status()
    data = resp.json()
    if not data.get("ok"):
        raise RuntimeError(f"Telegram API error: {data}")
    return data
