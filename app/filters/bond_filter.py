# app/filters/bond_filter.py

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import List, Optional


@dataclass
class BondFilter:
    """
    Фильтр облигаций.

    Все параметры являются опциональными.
    Если параметр не задан, фильтрация по нему не выполняется.
    """

    # Валюта
    currency: Optional[str] = "rub"

    # Цена облигации
    min_price: Optional[Decimal] = None
    max_price: Optional[Decimal] = None

    # Номинал
    min_nominal: Optional[Decimal] = None
    max_nominal: Optional[Decimal] = None

    # Купонная ставка
    min_coupon: Optional[Decimal] = None
    max_coupon: Optional[Decimal] = None

    # Предварительный фильтр по доходности
    min_yield: Optional[Decimal] = None
    max_yield: Optional[Decimal] = None

    # Минимальный срок до погашения облигации
    min_months_to_maturity: Optional[int] = None

    # НКД
    min_aci: Optional[Decimal] = None
    max_aci: Optional[Decimal] = None

    # Срок погашения
    maturity_after: Optional[datetime] = None
    maturity_before: Optional[datetime] = None

    # Доходность к погашению
    min_ytm: Optional[Decimal] = None
    max_ytm: Optional[Decimal] = None

    # Рейтинг эмитента
    issuer_ratings: Optional[List[str]] = None
    min_issuer_rating: Optional[str] = None

    # Доступность торгов
    only_buy_available: bool = True
    only_sell_available: bool = False

    # Исключения
    exclude_qualified: bool = True
    exclude_floating: bool = False
    exclude_amortization: bool = False
    exclude_perpetual: bool = True

    # Поиск по инструменту
    class_code: Optional[str] = None
    ticker_contains: Optional[str] = None
    name_contains: Optional[str] = None
