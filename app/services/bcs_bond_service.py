from app.models.bcs_bond import BondInfo
from app.filters.bcs_bond_filter import BondFilterBuilder


class BondRepository:
    # Общее хранилище для всей программы: {ticker: BondInfo}
    # Использование словаря гарантирует, что облигации не продублируются
    _registry = {}

    @classmethod
    def add_from_raw_data(cls, data_list: list) -> None:
        """Парсит данные из нового запроса и ДОБАВЛЯЕТ их в существующую базу."""
        if not isinstance(data_list, list):
            return

        for item in data_list:
            if isinstance(item, dict):
                try:
                    # Парсим сырой словарь в объект датакласса
                    bond = BondInfo.from_dict(item)

                    # Сохраняем в реестр. Если такой тикер уже был,
                    # данные просто обновятся актуальными из нового запроса
                    cls._registry[bond.ticker] = bond

                except Exception as e:
                    print(f"Пропущена облигация из-за ошибки: {e}")
                    continue

    @classmethod
    def get_all(cls):
        """Возвращает плоский список всех накопленных облигаций."""
        return list(cls._registry.values())

    @classmethod
    def filter(cls) -> "BondFilterBuilder":
        """Инициализирует цепочку фильтрации на основе всех накопленных данных."""
        return BondFilterBuilder(cls.get_all())
