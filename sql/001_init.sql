-- Esquema inicial. Se ejecuta automáticamente al crear el contenedor de Postgres.

CREATE TABLE IF NOT EXISTS collection_runs (
    id            BIGSERIAL PRIMARY KEY,
    started_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
    finished_at   TIMESTAMPTZ,
    site_id       TEXT NOT NULL,
    status        TEXT NOT NULL DEFAULT 'running',  -- running | ok | error
    items_seen    INTEGER NOT NULL DEFAULT 0,
    error         TEXT
);

CREATE TABLE IF NOT EXISTS sellers (
    seller_id     BIGINT PRIMARY KEY,
    nickname      TEXT,
    first_seen    TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS items (
    item_id       TEXT PRIMARY KEY,           -- ej: MLA123456789
    site_id       TEXT NOT NULL,
    title         TEXT NOT NULL,
    segment       TEXT,                       -- mate, termo, kit_matero, etc.
    category_id   TEXT,
    seller_id     BIGINT REFERENCES sellers(seller_id),
    permalink     TEXT,
    condition     TEXT,
    official_store_id BIGINT,
    first_seen    TIMESTAMPTZ NOT NULL DEFAULT now(),
    last_seen     TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_items_segment ON items(segment);
CREATE INDEX IF NOT EXISTS idx_items_seller ON items(seller_id);

-- Una fila por ítem y por corrida: es la base de todo el análisis histórico.
CREATE TABLE IF NOT EXISTS item_snapshots (
    id                 BIGSERIAL PRIMARY KEY,
    run_id             BIGINT NOT NULL REFERENCES collection_runs(id),
    item_id            TEXT NOT NULL REFERENCES items(item_id),
    captured_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
    price              NUMERIC(14,2),
    currency_id        TEXT,
    sold_quantity_ref  INTEGER,   -- valor REFERENCIAL (rango), no exacto
    available_quantity_ref INTEGER,
    listing_type_id    TEXT,      -- gold_special, gold_pro, etc.
    free_shipping      BOOLEAN,
    logistic_type      TEXT,      -- fulfillment (full), xd_drop_off, etc.
    UNIQUE (run_id, item_id)
);
CREATE INDEX IF NOT EXISTS idx_snap_item_time ON item_snapshots(item_id, captured_at DESC);

-- Estadísticas diarias de precio por segmento (para el dashboard).
CREATE OR REPLACE VIEW v_daily_segment_prices AS
SELECT
    date_trunc('day', s.captured_at)::date AS day,
    i.segment,
    count(*)                                   AS listings,
    round(avg(s.price), 2)                     AS avg_price,
    percentile_cont(0.5) WITHIN GROUP (ORDER BY s.price) AS median_price,
    percentile_cont(0.25) WITHIN GROUP (ORDER BY s.price) AS p25_price,
    percentile_cont(0.75) WITHIN GROUP (ORDER BY s.price) AS p75_price
FROM item_snapshots s
JOIN items i USING (item_id)
GROUP BY 1, 2;

-- Estimación de movimiento de ventas entre snapshots consecutivos.
CREATE OR REPLACE VIEW v_sales_delta AS
SELECT
    item_id,
    captured_at,
    sold_quantity_ref,
    sold_quantity_ref - lag(sold_quantity_ref) OVER (
        PARTITION BY item_id ORDER BY captured_at
    ) AS delta_ref
FROM item_snapshots;
