import os
from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.getenv("BASE_URL")
SELENIUM_DRIVER_PATH = os.getenv("SELENIUM_DRIVER_PATH")
EMAIL = os.getenv("EMAIL")
PASSWORD = os.getenv("PASSWORD")
