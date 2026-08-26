import os
import requests
import json
from typing import Any
from utils.const import auth_url, create_customer_url, create_trade_url, create_contract_url, update_url, headers


class Hivet:

    def __init__(self):
        self.token = ""

    def get_token(self):
        """Authenticates against the Hive API and stores the bearer token."""
        login = os.getenv("LOGIN")
        password = os.getenv("PASSWORD")
        if not login or not password:
            raise ValueError("LOGIN and PASSWORD environment variables must be set")
        url = auth_url.format(login=login, pwd=password)
        response = requests.get(url, headers={"Content-Type": "application/json", "Accept": "*/*"})
        if response.status_code == 200:
            self.token = response.json()["access_token"]
        else:
            raise ConnectionError(f"Authentication failed: HTTP {response.status_code}")

    def _post(self, url: str, payload: Any) -> dict[str, Any]:
        """Posts to the Hive API, retries once on 401, and returns a parsed response dict."""
        request_headers = {**headers, "Authorization": f"Bearer {self.token}"}
        response = requests.post(url, headers=request_headers, data=payload)
        if response.status_code == 401:
            self.get_token()
            request_headers["Authorization"] = f"Bearer {self.token}"
            response = requests.post(url, headers=request_headers, data=payload)
        try:
            fixed = response.content.decode("utf-8").replace('"logMessages":}', '"logMessages": null}')
            return json.loads(fixed)
        except json.decoder.JSONDecodeError:
            return {"exception": response.text, "status": "FAILED", "message": f"HTTP {response.status_code}"}

    def create_customer(self, payload: Any) -> dict[str, Any]:
        """Creates a new customer."""
        return self._post(create_customer_url, payload)

    def create_trade(self, payload: Any) -> dict[str, Any]:
        """Creates a new trade."""
        return self._post(create_trade_url, payload)

    def create_contract(self, payload: Any) -> dict[str, Any]:
        """Creates a new loan deal (contract)."""
        return self._post(create_contract_url, payload)

    def update_customer(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Updates an existing customer."""
        return self._post(update_url, json.dumps(payload))
