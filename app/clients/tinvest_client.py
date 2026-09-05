from decimal import Decimal
from typing import Dict, List, Optional

from t_tech.invest import Client, InstrumentStatus
from t_tech.invest.utils import quotation_to_decimal

from app.config.settings import Settings

from datetime import datetime, timezone
from t_tech.invest import GetBondCouponsRequest


class TInvestClient:

    def __init__(self):
        Settings.validate()
        self._token = Settings.TINVEST_TOKEN
        self.TARGET_HOST = "invest-public-api.tbank.ru"

    def get_bonds(self):
        with Client(self._token, target=self.TARGET_HOST) as client:
            response = client.instruments.bonds(
                instrument_status=InstrumentStatus.INSTRUMENT_STATUS_BASE
            )

        return response.instruments

    def get_last_prices(
        self,
        figies: List[str],
    ) -> Dict[str, Decimal]:

        if not figies:
            return {}

        with Client(self._token) as client:
            response = client.market_data.get_last_prices(
                figi=figies
            )

        return {
            item.figi: quotation_to_decimal(item.price)
            for item in response.last_prices
        }

    def get_bond_last_price(
        self,
        figi: str,
    ) -> Optional[Decimal]:

        prices = self.get_last_prices([figi])

        return prices.get(figi)

    def get_bond_coupons(
            self,
            figi: str,
            from_date: datetime,
            to_date: datetime,
    ):
        with Client(self._token) as client:
            response = client.instruments.get_bond_coupons(
                figi=figi,
                from_=from_date,
                to=to_date,
            )

        return response.events

    def ping(self) -> bool:
        try:
            with Client(self._token) as client:
                client.users.get_accounts()

            return True

        except Exception:
            return False