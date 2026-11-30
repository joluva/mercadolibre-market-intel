# Diseño
- Tabla `items` (dimensión) + `item_snapshots` (hechos por corrida) = histórico para estacionalidad.
- Ventas estimadas: `v_sales_delta` (diferencia de `sold_quantity_ref` entre snapshots).
- Próximos pasos: clasificación de segmentos por título/atributos, alertas de precio, seller_snapshots.
