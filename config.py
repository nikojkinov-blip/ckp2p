import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", 0))
MANAGER_LINK = os.getenv("MANAGER_LINK", "https://t.me/telegram")
