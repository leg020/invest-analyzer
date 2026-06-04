from decimal import Decimal

from app.filters.bond_filter import BondFilter
from app.services.bond_service import BondService


def main():
    service = BondService()

    filter_params = BondFilter(
        currency="rub",

        # Цена уже в рублях, а не в процентах
        min_price=Decimal("900"),
        max_price=Decimal("1010"),

        # Предварительный фильтр по додности
        #min_yield=Decimal('10'),
        #max_yield=Decimal('30'),

        # Минимальное число месяцев до погашения облигации
        min_months_to_maturity=3,

        # Фильтр по купонному доходу
        min_coupon=Decimal('12'),
        max_coupon=Decimal('24'),

        only_buy_available=True,

        exclude_qualified=False,
        exclude_floating=True,
        exclude_amortization=True,
        exclude_perpetual=True
    )

    bonds = service.filter_bonds(filter_params)

    print(f"Found bonds: {len(bonds)}")
    print("-" * 160)

    for bond in bonds:
        print(
            f"Ticker: {bond.ticker:<15}"
            f" | Name: {bond.name[:45]:<45}"
            f" | Price %: {str(bond.price_percent):<10}"
            f" | Price value: {str(bond.price_value):<12}"
            f" | Nominal: {str(bond.nominal):<8}"
            f" | Currency: {bond.currency:<5}"
            f" | Buy: {bond.buy_available}"
        )


if __name__ == "__main__":
    main()
