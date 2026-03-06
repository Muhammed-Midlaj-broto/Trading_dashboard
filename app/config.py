import os
from dotenv import load_dotenv

load_dotenv()


class Settings:

    BINANCE_API_KEY = os.getenv("BINANCE_API_KEY")
    BINANCE_SECRET_KEY = os.getenv("BINANCE_SECRET_KEY")
    BASE_URL = os.getenv("BASE_URL")


settings = Settings()