from app.clients.bcs_authorization import BcsAutorization
import requests


class BcsClient(BcsAutorization):

    def __init__(self):
        super(BcsClient, self).__init__()

    def get_instruments_by_type(self, type, size=50, page=0):
        # self.get_token()
        headers = {
            'Accept': 'application/json',
            'Authorization': f'{self.token_type} {self.access_token}'
        }
        return requests.get(url=f"https://be.broker.ru/trade-api-information-service/api/v1/instruments/by-type?type={type}&page={page}&size={size}", headers=headers).json()
