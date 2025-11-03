from dotenv import load_dotenv
import os

load_dotenv()

ADMITAD_CLIENT_ID = os.getenv("ADMITAD_CLIENT_ID")
ADMITAD_CLIENT_SECRET = os.getenv("ADMITAD_CLIENT_SECRET")
ADMITAD_WEBSITE_ID = os.getenv("ADMITAD_WEBSITE_ID")
ADMITAD_MARKET_CAMPAIGN_ID = os.getenv("ADMITAD_MARKET_CAMPAIGN_ID")

TG_BOT_TOKEN = os.getenv("TG_BOT_TOKEN")
TG_CHANNEL = os.getenv("TG_CHANNEL")
