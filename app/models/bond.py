# app/models/bond.py

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Optional


@dataclass(frozen=True)
class Bond:
    figi: str
    ticker: str
    name: str
    class_code: str
    currency: str

    nominal: Decimal
    yield_to_maturity: Optional[Decimal]

    price_percent: Optional[Decimal]
    price_value: Optional[Decimal]

    issuer_rating: Optional[str]

    coupon_rate: Optional[Decimal]
    aci_value: Decimal
    maturity_date: Optional[datetime]

    floating_coupon: bool
    amortization: bool
    perpetual: bool

    buy_available: bool
    sell_available: bool
    for_qual_investor: bool
    coupon_quantity_per_year: int
