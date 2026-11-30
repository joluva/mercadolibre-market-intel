import logging
from pathlib import Path

import yaml

from . import db
from .client import MLClient
from .config import settings

log = logging.getLogger("mlmarket")
TERMS_FILE = Path("config/search_terms.yml")


def load_terms() -> list[dict]:
    return yaml.safe_load(TERMS_FILE.read_text())["terms"]


def collect() -> int:
    """Corre una recolección completa: todos los términos, paginando. Devuelve ítems vistos."""
    client = MLClient()
    conn = db.connect()
    run_id = db.start_run(conn)
    seen = 0
    try:
        for term in load_terms():
            for page in range(settings.max_pages_per_term):
                data = client.search(term["q"], offset=page * 50, limit=50)
                results = data.get("results", [])
                if not results:
                    break
                for it in results:
                    db.upsert_item(conn, it, term["segment"])
                    db.insert_snapshot(conn, run_id, it)
                    seen += 1
                conn.commit()
                log.info("%s página %d: %d ítems", term["q"], page + 1, len(results))
        db.finish_run(conn, run_id, "ok", seen)
    except Exception as e:  # noqa: BLE001
        conn.rollback()
        db.finish_run(conn, run_id, "error", seen, str(e))
        raise
    finally:
        conn.close()
    return seen
