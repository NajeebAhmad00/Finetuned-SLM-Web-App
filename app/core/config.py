import os

from dotenv import load_dotenv

load_dotenv()

SESSION_SECRET = os.getenv('SESSION_SECRET')