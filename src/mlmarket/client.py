import time

import httpx

from .auth import TokenProvider
from .config import settings

BASE = "https://api.mercadolibre.com"


class MLClient:
    def __init__(self) -> None:
        self.tokens = TokenProvider()
        self.http = httpx.Client(base_url=BASE, timeout=30)

    def _get(self, path: str, params: dict | None = None, retries: int = 4) -> dict:
        for attempt in range(retries):
            r = self.http.get(
                path,
                params=params,
                headers={"Authorization": f"Bearer {self.tokens.get()}"},
            )
            if r.status_code in (429, 500, 502, 503, 504):
                time.sleep(2 ** attempt)
                continue
            r.raise_for_status()
            time.sleep(settings.request_delay_seconds)
            return r.json()
        r.raise_for_status()
        return {}

    def search(self, q: str, offset: int = 0, limit: int = 50, **extra) -> dict:
        params = {"q": q, "offset": offset, "limit": limit, **extra}
        return self._get(f"/sites/{settings.ml_site_id}/search", params)

    def items(self, ids: list[str]) -> list[dict]:
        out: list[dict] = []
        for i in range(0, len(ids), 20):  # multiget: máx. 20 ids
            chunk = ids[i : i + 20]
            out += self._get("/items", {"ids": ",".join(chunk)}) or []
        return out
