from app.clients.bcs_client import BcsClient
from app.services.bcs_bond_service import BondRepository
import time


current_page = 0
a = BcsClient()
a.get_token()

while True:
    try:
        print(f"Загрузка страницы {current_page}...")
        data = a.get_instruments_by_type(type='BONDS', page=current_page)

        if not data:
            print("Получен пустой список. Сбор данных завершен.")
            break
        BondRepository.add_from_raw_data(data)
        current_page += 1
        time.sleep(1)

    except Exception as e:
        print(f"Ошибка на странице {current_page}: {e}")
        time.sleep(5)  # Увеличиваем паузу при сбое
        a.get_token()
        continue

all_bonds = BondRepository.get_all()
filter_bonds = BondRepository.filter()\
    .by_currency("RUB")\
    .only_unblocked()\
    .by_credit_ratings(allowed_ratings=['max', 'high', 'middle'])\
    .by_min_coupon_rate(14.0)\
    .by_max_price_in_money(1010.0)\
    .by_face_value(exact_value=1000.0)\
    .by_amortization(has_amortization=False)\
    .by_coupon_type("Постоянный")\
    .execute()


print(f'Номер | Название | Куп. дох. | Кол-во куп. в год | Рейтинг | Див. дох.')
for row in filter_bonds:
    print(f'{row.isin} - {row.displayName} - {row.couponRate} - {row.couponsPerYear} - {row.creditRating} - {row.dividendYield}')