from dataclasses import replace
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import List, Optional

from t_tech.invest.utils import quotation_to_decimal

from app.clients.tinvest_client import TInvestClient
from app.filters.bond_filter import BondFilter
from app.models.bond import Bond
from app.services.issuer_rating_service import IssuerRatingService


class BondService:
    RATING_ORDER = {
        "AAA": 1,
        "AA+": 2,
        "AA": 3,
        "AA-": 4,
        "A+": 5,
        "A": 6,
        "A-": 7,
        "BBB+": 8,
        "BBB": 9,
        "BBB-": 10,
        "BB+": 11,
        "BB": 12,
        "BB-": 13,
        "B+": 14,
        "B": 15,
        "B-": 16,
    }

    def __init__(self):
        self.client = TInvestClient()
        self.rating_service = IssuerRatingService()
        self.bonds: List[Bond] = []

    def load_bonds(self) -> List[Bond]:
        raw_bonds = self.client.get_bonds()

        figies = [bond.figi for bond in raw_bonds]
        prices = self.client.get_last_prices(figies)

        self.bonds = []

        for bond in raw_bonds:
            bond_nominal = quotation_to_decimal(bond.nominal)

            price_percent = prices.get(bond.figi)

            price_value = None
            if price_percent is not None:
                price_value = (
                    bond_nominal
                    * price_percent
                    / Decimal("100")
                )

            yield_to_maturity = self._calculate_yield_to_maturity(
                nominal=bond_nominal,
                price_value=price_value,
                maturity_date=bond.maturity_date,
            )

            self.bonds.append(
                Bond(
                    figi=bond.figi,
                    ticker=bond.ticker,
                    name=bond.name,
                    class_code=bond.class_code,
                    currency=bond.currency,

                    nominal=bond_nominal,

                    price_percent=price_percent,
                    price_value=price_value,

                    issuer_rating=self.rating_service.get_rating_by_bond_name(
                        bond.name
                    ),

                    yield_to_maturity=yield_to_maturity,

                    coupon_quantity_per_year=bond.coupon_quantity_per_year,
                    coupon_rate=None,

                    aci_value=quotation_to_decimal(bond.aci_value),
                    maturity_date=bond.maturity_date,

                    floating_coupon=bond.floating_coupon_flag,
                    amortization=bond.amortization_flag,
                    perpetual=bond.perpetual_flag,

                    buy_available=bond.buy_available_flag,
                    sell_available=bond.sell_available_flag,
                    for_qual_investor=bond.for_qual_investor_flag,
                )
            )

        return self.bonds

    def filter_bonds(
        self,
        filter_params: BondFilter,
    ) -> List[Bond]:

        self.load_bonds()

        self._filter_by_currency(filter_params)
        self._filter_by_price(filter_params)
        self._filter_by_nominal(filter_params)
        self._filter_by_aci(filter_params)
        self._filter_by_maturity(filter_params)
        self._filter_by_rating(filter_params)
        self._filter_by_availability(filter_params)
        self._filter_by_exclusions(filter_params)
        self._filter_by_search(filter_params)

        self._filter_by_months_to_maturity(filter_params)

        # Предварительный расчет доходности
        self._filter_by_yield(filter_params)

        # Самая медленная фильтрация — строго последней
        self._filter_by_coupon(filter_params)

        return self.bonds

    def _filter_by_currency(
        self,
        filter_params: BondFilter,
    ) -> None:

        if not filter_params.currency:
            return

        self.bonds = [
            bond
            for bond in self.bonds
            if bond.currency == filter_params.currency
        ]

    def _filter_by_price(
        self,
        filter_params: BondFilter,
    ) -> None:

        if filter_params.min_price is not None:
            self.bonds = [
                bond
                for bond in self.bonds
                if (
                    bond.price_value is not None
                    and bond.price_value >= filter_params.min_price
                )
            ]

        if filter_params.max_price is not None:
            self.bonds = [
                bond
                for bond in self.bonds
                if (
                    bond.price_value is not None
                    and bond.price_value <= filter_params.max_price
                )
            ]

    def _filter_by_nominal(
        self,
        filter_params: BondFilter,
    ) -> None:

        if filter_params.min_nominal is not None:
            self.bonds = [
                bond
                for bond in self.bonds
                if bond.nominal >= filter_params.min_nominal
            ]

        if filter_params.max_nominal is not None:
            self.bonds = [
                bond
                for bond in self.bonds
                if bond.nominal <= filter_params.max_nominal
            ]

    def _filter_by_aci(
        self,
        filter_params: BondFilter,
    ) -> None:

        if filter_params.min_aci is not None:
            self.bonds = [
                bond
                for bond in self.bonds
                if bond.aci_value >= filter_params.min_aci
            ]

        if filter_params.max_aci is not None:
            self.bonds = [
                bond
                for bond in self.bonds
                if bond.aci_value <= filter_params.max_aci
            ]

    def _filter_by_maturity(
        self,
        filter_params: BondFilter,
    ) -> None:

        if filter_params.maturity_after is not None:
            self.bonds = [
                bond
                for bond in self.bonds
                if (
                    bond.maturity_date is not None
                    and bond.maturity_date >= filter_params.maturity_after
                )
            ]

        if filter_params.maturity_before is not None:
            self.bonds = [
                bond
                for bond in self.bonds
                if (
                    bond.maturity_date is not None
                    and bond.maturity_date <= filter_params.maturity_before
                )
            ]

    def _filter_by_rating(
        self,
        filter_params: BondFilter,
    ) -> None:

        if filter_params.issuer_ratings:
            self.bonds = [
                bond
                for bond in self.bonds
                if bond.issuer_rating in filter_params.issuer_ratings
            ]

        if filter_params.min_issuer_rating:
            self.bonds = [
                bond
                for bond in self.bonds
                if self._is_rating_at_least(
                    bond.issuer_rating,
                    filter_params.min_issuer_rating,
                )
            ]

    def _filter_by_availability(
        self,
        filter_params: BondFilter,
    ) -> None:

        if filter_params.only_buy_available:
            self.bonds = [
                bond
                for bond in self.bonds
                if bond.buy_available
            ]

        if filter_params.only_sell_available:
            self.bonds = [
                bond
                for bond in self.bonds
                if bond.sell_available
            ]

    def _filter_by_exclusions(
        self,
        filter_params: BondFilter,
    ) -> None:

        if filter_params.exclude_qualified:
            self.bonds = [
                bond
                for bond in self.bonds
                if not bond.for_qual_investor
            ]

        if filter_params.exclude_floating:
            self.bonds = [
                bond
                for bond in self.bonds
                if not bond.floating_coupon
            ]

        if filter_params.exclude_amortization:
            self.bonds = [
                bond
                for bond in self.bonds
                if not bond.amortization
            ]

        if filter_params.exclude_perpetual:
            self.bonds = [
                bond
                for bond in self.bonds
                if not bond.perpetual
            ]

    def _filter_by_search(
        self,
        filter_params: BondFilter,
    ) -> None:

        if filter_params.class_code:
            self.bonds = [
                bond
                for bond in self.bonds
                if bond.class_code == filter_params.class_code
            ]

        if filter_params.ticker_contains:
            value = filter_params.ticker_contains.lower()

            self.bonds = [
                bond
                for bond in self.bonds
                if value in bond.ticker.lower()
            ]

        if filter_params.name_contains:
            value = filter_params.name_contains.lower()

            self.bonds = [
                bond
                for bond in self.bonds
                if value in bond.name.lower()
            ]

    def _filter_by_coupon(
        self,
        filter_params: BondFilter,
    ) -> None:

        if (
            filter_params.min_coupon is None
            and filter_params.max_coupon is None
        ):
            return

        filtered_bonds = []

        for bond in self.bonds:
            coupon_rate = self._get_coupon_rate_for_bond(bond)

            if coupon_rate is None:
                continue

            if filter_params.min_coupon is not None:
                if coupon_rate < filter_params.min_coupon:
                    continue

            if filter_params.max_coupon is not None:
                if coupon_rate > filter_params.max_coupon:
                    continue

            filtered_bonds.append(
                replace(
                    bond,
                    coupon_rate=coupon_rate,
                )
            )

        self.bonds = filtered_bonds

    def _get_coupon_rate_for_bond(
        self,
        bond: Bond,
    ) -> Optional[Decimal]:

        try:
            coupons = self.client.get_bond_coupons(
                figi=bond.figi,
                from_date=datetime.now(timezone.utc),
                to_date=datetime.now(timezone.utc) + timedelta(days=370),
            )

            if not coupons:
                return None

            coupon_value = quotation_to_decimal(
                coupons[0].pay_one_bond
            )

            if bond.nominal == 0:
                return None

            if bond.coupon_quantity_per_year == 0:
                return None

            return (
                coupon_value
                * Decimal(str(bond.coupon_quantity_per_year))
                / bond.nominal
                * Decimal("100")
            )

        except Exception:
            return None

    def _is_rating_at_least(
        self,
        actual_rating: Optional[str],
        minimum_rating: str,
    ) -> bool:

        if actual_rating is None:
            return False

        actual = self.RATING_ORDER.get(actual_rating)
        minimum = self.RATING_ORDER.get(minimum_rating)

        if actual is None or minimum is None:
            return False

        return actual <= minimum

    def _calculate_yield_to_maturity(
            self,
            nominal: Decimal,
            price_value: Optional[Decimal],
            maturity_date,
    ) -> Optional[Decimal]:

        if price_value is None:
            return None

        if price_value <= 0:
            return None

        if maturity_date is None:
            return None

        now = datetime.now(timezone.utc)

        days_to_maturity = (maturity_date - now).days

        if days_to_maturity <= 0:
            return None

        return (
                (nominal - price_value)
                / price_value
                * Decimal("365")
                / Decimal(str(days_to_maturity))
                * Decimal("100")
        )

    def _filter_by_yield(
            self,
            filter_params: BondFilter,
    ) -> None:

        if filter_params.min_yield is not None:
            self.bonds = [
                bond
                for bond in self.bonds
                if (
                        bond.yield_to_maturity is not None
                        and bond.yield_to_maturity >= filter_params.min_yield
                )
            ]

        if filter_params.max_yield is not None:
            self.bonds = [
                bond
                for bond in self.bonds
                if (
                        bond.yield_to_maturity is not None
                        and bond.yield_to_maturity <= filter_params.max_yield
                )
            ]

    def _filter_by_months_to_maturity(
            self,
            filter_params: BondFilter,
    ) -> None:

        if filter_params.min_months_to_maturity is None:
            return

        min_date = (
                datetime.now(timezone.utc)
                + timedelta(
            days=30 * filter_params.min_months_to_maturity
        )
        )

        self.bonds = [
            bond
            for bond in self.bonds
            if (
                    bond.maturity_date is not None
                    and bond.maturity_date >= min_date
            )
        ]