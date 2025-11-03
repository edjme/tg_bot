# bot/http_utils.py
import requests

DEFAULT_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/119.0 Safari/537.36"
}

def get_bytes(url: str, timeout: int = 20) -> bytes:
    resp = requests.get(url, timeout=timeout, headers=DEFAULT_HEADERS, allow_redirects=True)
    resp.raise_for_status()
    # Бывает, что сервак не ставит правильный Content-Type.
    # Но если он есть и не image/* — лучше отказаться.
    ctype = resp.headers.get("Content-Type", "")
    if ctype and not ctype.startswith("image/"):
        raise ValueError(f"Not an image response: {ctype}")
    return resp.content
