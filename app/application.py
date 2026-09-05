from app.clients.bcs_client import BcsClient
from app.models.bcs_bond import BondInfo
from app.services.bcs_bond_service import BondRepository



a = BcsClient()
c = a.get_instruments_by_type(type='BONDS')
BondRepository.add_from_raw_data(c)
c = a.get_instruments_by_type(type='BONDS', page=1)
BondRepository.add_from_raw_data(c)
all_bonds = BondRepository.get_all()
filter_bonds = BondRepository.filter()\
    .by_currency("RUB")\
    .only_unblocked()\
    .by_min_coupon_rate(12.0)\
    .by_max_price_in_money(1010.0)\
    .by_face_value(exact_value=1000.0)\
    .execute()
pass