import requests
import os


class BcsAutorization:

    def __init__(self):
        self.refresh_token = os.getenv('BCS_TOKEN')
        self.access_token = None
        self.token_type = None


    def get_token(self):
        headers = {
            'Content-Type': 'application/x-www-form-urlencoded',
            'Accept': 'application/json'
        }
        data = {
            "client_id": "trade-api-read",
            "refresh_token": self.refresh_token,
            "grant_type": "refresh_token"
        }
        responce = requests.post(url='https://be.broker.ru/trade-api-keycloak/realms/tradeapi/protocol/openid-connect/token', headers=headers, data=data, verify=False).json()
        self.access_token = responce['access_token']
        self.token_type = responce['token_type']
