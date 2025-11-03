from __future__ import annotations

import atexit
import sqlite3
import time
from pathlib import Path
from typing import Dict

DB_PATH = Path("data/items.db")
DB_PATH.parent.mkdir(exist_ok=True)

_conn = sqlite3.connect(DB_PATH)
_conn.execute(
    """
    CREATE TABLE IF NOT EXISTS items(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        price REAL,
        image_url TEXT,
        market_url TEXT,
        affiliate_url TEXT,
        score REAL,
        ts INTEGER
    )
    """
)
_conn.commit()


@atexit.register
def _close_connection() -> None:
    try:
        _conn.close()
    except Exception:
        pass


def save_item(item: Dict) -> None:
    with _conn:
        _conn.execute(
            """
            INSERT INTO items(
                title, price, image_url, market_url, affiliate_url, score, ts
            ) VALUES(?,?,?,?,?,?,?)
            """,
            (
                item.get("title"),
                item.get("price"),
                item.get("image_url"),
                item.get("market_url"),
                item.get("affiliate_url"),
                item.get("score"),
                int(time.time()),
            ),
        )
