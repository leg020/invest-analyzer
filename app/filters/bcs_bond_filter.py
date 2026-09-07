

class BondFilterBuilder:
    def __init__(self, bonds):
        # Храним текущую выборку на данном этапе фильтрации
        self._bonds = bonds

    def by_currency(self, currency: str) -> "BondFilterBuilder":
        """Фильтр по валюте (если передан пустой или None — пропускает)."""
        if currency:
            self._bonds = [b for b in self._bonds if b.tradingCurrency == currency]
        return self

    def by_country(self, country: str) -> "BondFilterBuilder":
        """Фильтр по стране."""
        if country:
            self._bonds = [b for b in self._bonds if b.businessCountry.lower() == country.lower()]
        return self

    def only_unblocked(self) -> "BondFilterBuilder":
        """Оставить только незаблокированные облигации."""
        self._bonds = [b for b in self._bonds if not b.isBlocked]
        return self

    def by_min_coupon_rate(self, min_rate: float) -> "BondFilterBuilder":
        """Фильтр по минимальной ставке купона."""
        if min_rate is not None:
            self._bonds = [b for b in self._bonds if b.couponRate >= min_rate]
        return self

    def for_unqualified_investors(self) -> "BondFilterBuilder":
        """Только для неквалифицированных инвесторов."""
        self._bonds = [b for b in self._bonds if b.availableForUnqualified or not b.isQualifiedOnly]
        return self

    def by_max_price_in_money(self, max_price: float, current_price_pct_field: str = None) -> "BondFilterBuilder":
        """Фильтр по максимальной стоимости одной облигации в денежном выражении.

        Поскольку в базовых данных нет поля текущей цены (оно обычно идет из стакана/рыночных данных),
        мы закладываем логику: (Процент_Цены * Номинал) / 100.

        :param max_price: Максимальная сумма в валюте номинала (например, 1050 USD)
        :param current_price_pct_field: Сюда можно передать текущий процент цены, если вы подтягиваете его извне
        """
        if max_price is not None:
            filtered = []
            for b in self._bonds:
                # Если у вас появится рыночная цена в процентах (например, 99.5), используем её.
                # Если её нет, временно считаем по номиналу (100%)
                price_pct = current_price_pct_field if current_price_pct_field is not None else 100.0

                # Рассчитываем реальную стоимость облигации в деньгах
                actual_money_price = (b.faceValue * price_pct) / 100.0

                if actual_money_price <= max_price:
                    filtered.append(b)
            self._bonds = filtered
        return self

    def by_credit_ratings(self, allowed_ratings) -> "BondFilterBuilder":
        """Фильтр по кредитному рейтингу.

        Пропускает облигацию, если её рейтинг входит в список разрешенных.
        Пример: allowed_ratings=['AAA', 'AA+', 'min']
        """
        if allowed_ratings:
            # Приводим к нижнему регистру для защиты от разного регистра в API (AAA vs aaa)
            allowed_ratings_lower = [r.lower() for r in allowed_ratings]
            self._bonds = [
                b for b in self._bonds
                if b.creditRating and b.creditRating.lower() in allowed_ratings_lower
            ]
        return self

    def by_face_value(self, min_value: float = None, max_value: float = None,
                      exact_value: float = None) -> "BondFilterBuilder":
        """Фильтр по номиналу облигации.

        Можно использовать либо точное совпадение (exact_value),
        либо диапазон (min_value и/или max_value).
        """
        # 1. Если передан точный номинал
        if exact_value is not None:
            self._bonds = [b for b in self._bonds if b.faceValue == exact_value]
            return self

        # 2. Если передан диапазон "от" и/или "до"
        if min_value is not None:
            self._bonds = [b for b in self._bonds if b.faceValue >= min_value]
        if max_value is not None:
            self._bonds = [b for b in self._bonds if b.faceValue <= max_value]

        return self

    def by_coupon_type(self, coupon_types) -> "BondFilterBuilder":
        """Фильтр по типу купона (поле couponTypeName).

        Принимает либо строку (например, 'Постоянный'),
        либо список строк (например, ['Постоянный', 'Плавающий']).
        """
        if not coupon_types:
            return self

        # Переводим входные данные в список строк в нижнем регистре для надежности
        if isinstance(coupon_types, str):
            target_types = [coupon_types.lower()]
        else:
            target_types = [t.lower() for t in coupon_types]

        self._bonds = [
            b for b in self._bonds
            if b.couponTypeName and b.couponTypeName.lower() in target_types
        ]
        return self

    def by_amortization(self, has_amortization: bool) -> "BondFilterBuilder":
        """Фильтр по наличию амортизации долга (поле amortisedMty).

        :param has_amortization: True — только с амортизацией, False — только без неё.
        """
        if has_amortization is not None:
            self._bonds = [b for b in self._bonds if b.amortisedMty == has_amortization]
        return self

    def execute(self):
        """Финальный метод: завершает цепочку и возвращает итоговый узкий список."""
        return self._bonds
