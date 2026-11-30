import psycopg

from .config import settings


def connect() -> psycopg.Connection:
    return psycopg.connect(settings.database_url, autocommit=False)


def start_run(conn: psycopg.Connection) -> int:
    row = conn.execute(
        "INSERT INTO collection_runs (site_id) VALUES (%s) RETURNING id",
        (settings.ml_site_id,),
    ).fetchone()
    conn.commit()
    return row[0]


def finish_run(conn, run_id: int, status: str, items_seen: int, error: str | None = None) -> None:
    conn.execute(
        "UPDATE collection_runs SET finished_at = now(), status = %s, items_seen = %s, error = %s "
        "WHERE id = %s",
        (status, items_seen, error, run_id),
    )
    conn.commit()


def upsert_item(conn, it: dict, segment: str) -> None:
    seller = (it.get("seller") or {}).get("id")
    if seller:
        conn.execute(
            "INSERT INTO sellers (seller_id) VALUES (%s) ON CONFLICT DO NOTHING", (seller,)
        )
    conn.execute(
        """
        INSERT INTO items (item_id, site_id, title, segment, category_id, seller_id,
                           permalink, condition, official_store_id)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
        ON CONFLICT (item_id) DO UPDATE
           SET title = EXCLUDED.title, last_seen = now(), category_id = EXCLUDED.category_id
        """,
        (
            it["id"], settings.ml_site_id, it.get("title"), segment, it.get("category_id"),
            seller, it.get("permalink"), it.get("condition"), it.get("official_store_id"),
        ),
    )


def insert_snapshot(conn, run_id: int, it: dict) -> None:
    ship = it.get("shipping") or {}
    conn.execute(
        """
        INSERT INTO item_snapshots (run_id, item_id, price, currency_id, sold_quantity_ref,
            available_quantity_ref, listing_type_id, free_shipping, logistic_type)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
        ON CONFLICT (run_id, item_id) DO NOTHING
        """,
        (
            run_id, it["id"], it.get("price"), it.get("currency_id"), it.get("sold_quantity"),
            it.get("available_quantity"), it.get("listing_type_id"),
            ship.get("free_shipping"), ship.get("logistic_type"),
        ),
    )
