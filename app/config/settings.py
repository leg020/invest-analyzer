import os

from dotenv import load_dotenv

load_dotenv()


class Settings:
    TINVEST_TOKEN = os.getenv("TINVEST_TOKEN")
    # Включаем встроенную верификацию сертификатов Т-Банка
    # os.environ["SSL_TBANK_VERIFY"] = "True"
    # os.environ["GRPC_DNS_RESOLVER"] = "native"

    # os.environ["GRPC_DEFAULT_SSL_ROOTS_FILE_PATH"] = os.path.abspath("russian_root.pem")

    @classmethod
    def validate(cls) -> None:
        if not cls.TINVEST_TOKEN:
            raise ValueError(
                "Environment variable 'TINVEST_TOKEN' is not configured."
            )