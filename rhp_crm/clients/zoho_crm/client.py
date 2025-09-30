import requests as rq

from .utils import urljoin

class Client:

    def __init__(self, base_url: str, base_account_url: str, auth_config: dict, token: str = None):
        self._base_url = base_url
        self._base_account_url = base_account_url
        self._auth_config = auth_config
        self._token = token if token else self._authenticate()

        self._session = rq.Session()
        self._session.headers = {
            "Authorization": f"Zoho-oauthtoken {self._token}"
        }
        
    def _authenticate(self):
        token_url = urljoin(self._base_account_url, "oauth/v2/token")
        res = rq.post(
            token_url,
            params={
                "refresh_token": self._auth_config.get("refresh_token"),
                "client_id": self._auth_config.get("client_id"),
                "client_secret": self._auth_config.get("client_secret"),
                "grant_type": "refresh_token"
            }
        )

        if res.status_code != 200:
            raise Exception(f"Failed to authenticate: {res.text}")

        return res.json().get("access_token")
    
    def search_contacts(self, query: str):
        search_url = urljoin(self._base_url, "crm/v8/Contacts/search")
        res = self._session.get(
            search_url,
            params={
                "criteria": query,
            }
        )
        return res
    
    def coql(self, query: str):
        coql_url = urljoin(self._base_url, "crm/v8/coql")
        res = self._session.post(
            coql_url,
            json={"select_query": query}
        )
        return res
    
    def create_contacts(self, contacts: list):
        create_url = urljoin(self._base_url, "crm/v8/Contacts")
        res = self._session.post(
            create_url,
            json={"data": contacts}
        )
        return res