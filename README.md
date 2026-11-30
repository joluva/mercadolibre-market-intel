# mercadolibre-market-intel

Sistema para monitorear el mercado de **mates y termos** en MercadoLibre Argentina (MLA):
precios, oferta, competencia y movimiento de ventas estimado.

> Nota: en los recursos públicos de la API, `sold_quantity` es **referencial (rangos)**.
> Las estimaciones de ventas se basan en la variación entre snapshots.

## Arquitectura
`MercadoLibre API → collector (Python) → PostgreSQL → vistas SQL → Metabase/Streamlit`

## Inicio rápido
```bash
cp .env.example .env        # completar credenciales
docker compose up -d --build
make collect                # primera recolección manual
make psql                   # consultar: SELECT * FROM v_daily_segment_prices;
```
Dashboard opcional: `docker compose --profile dashboard up -d` → http://localhost:3000

## Estructura
- `src/mlmarket/` código (auth, client, collector, db, cli)
- `sql/` esquema de la base de datos
- `config/search_terms.yml` términos y segmentos a monitorear
- `docker/`, `docker-compose.yml` infraestructura
- `docs/` notas de diseño
