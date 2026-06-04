import os

from dotenv import load_dotenv

load_dotenv()


class Settings:
    TINVEST_TOKEN = os.getenv("TINVEST_TOKEN")

    @classmethod
    def validate(cls) -> None:
        if not cls.TINVEST_TOKEN:
            raise ValueError(
                "Environment variable 'TINVEST_TOKEN' is not configured."
            )