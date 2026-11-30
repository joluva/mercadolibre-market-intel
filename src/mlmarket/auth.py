import time

import httpx

from .config import settings

TOKEN_URL = "https://api.mercadolibre.com/oauth/token"


class TokenProvider:
    """Token de aplicación (client_credentials). Verificar en la doc de MercadoLibre
    que este flujo siga disponible para tu app; si no, usar authorization_code + refresh_token."""

    def __init__(self) -> None:
        self._token: str | None = None
        self._expires_at = 0.0

    def get(self) -> str:
        if self._token and time.time() < self._expires_at - 60:
            return self._token
        r = httpx.post(
            TOKEN_URL,
            data={
                "grant_type": "client_credentials",
                "client_id": settings.ml_client_id,
                "client_secret": settings.ml_client_secret,
            },
            headers={"accept": "application/json"},
            timeout=20,
        )
        r.raise_for_status()
        data = r.json()
        self._token = data["access_token"]
        self._expires_at = time.time() + int(data.get("expires_in", 21600))
        return self._token
