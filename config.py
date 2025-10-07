import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv('BOT_TOKEN')
ADMIN_IDS = list(map(int, os.getenv('ADMIN_IDS', '').split(','))) if os.getenv('ADMIN_IDS') else []
DATABASE_PATH = os.getenv('DATABASE_PATH', 'bot_database.db')

def is_admin(user_id: int) -> bool:
    return user_id in ADMIN_IDS