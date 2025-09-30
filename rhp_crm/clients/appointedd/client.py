import requests as rq

from .utils import urljoin

class Client:
    BASE_URL = "https://json-api.appointedd.com"

    def __init__(self, auth_config: dict, token: str = None, version: str = "v2"):
        self._auth_config = auth_config
        self._version = version
        self._base_url = urljoin(self.BASE_URL, self._version)

        self._token = token if token else self._authenticate()

        self._session = rq.Session()
        self._session.headers = {
            "Authorization": f"Bearer {self._token}"
        }

    def _authenticate(self):
        token_url = urljoin(self._base_url, "oauth/tokens")
        res = rq.post(
            token_url,
            json={
                "client_id": self._auth_config.get("client_id"),
                "client_secret": self._auth_config.get("client_secret"),
                "grant_type": "client_credentials"
            }
        )
        if res.status_code != 200:
            raise Exception(f"Failed to authenticate: {res.text}")

        return res.json().get("access_token")
    

    def fetch_customers(self, filters: dict):
        url = urljoin(self._base_url, "customers")
        base_params = {
            "page[first]": 1000,
            **filters
        }
        customers = []
        has_next, cursor = True, None
        while has_next:
            print(f'cursor: {cursor}, has_next: {has_next}')
            res_customers = self._session.get(
                url,
                params={
                    **base_params,
                    'page[after]': cursor
                }
            )
            if res_customers.status_code != 200:
                print(f'Error fetching customers, {res_customers.json()}')
                break

            data = res_customers.json()
            customers += data['data']
            has_next = data['links'].get('next')
            cursor = customers[-1]['id']

        return customers