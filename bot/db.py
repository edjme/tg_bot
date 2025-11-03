import sqlite3, time
from pathlib import Path

DB_PATH = Path("data/items.db")
DB_PATH.parent.mkdir(exist_ok=True)

conn = sqlite3.connect(DB_PATH)
conn.execute("""CREATE TABLE IF NOT EXISTS items(
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 title TEXT, price REAL, image_url TEXT, market_url TEXT,
 affiliate_url TEXT, score REAL, ts INTEGER
)""")
conn.commit()

def save_item(item):
    conn.execute(
        "INSERT INTO items(title,price,image_url,market_url,affiliate_url,score,ts) VALUES(?,?,?,?,?,?,?)",
        (item["title"], item["price"], item["image_url"], item["market_url"], item["affiliate_url"], item["score"], int(time.time()))
    )
    conn.commit()
