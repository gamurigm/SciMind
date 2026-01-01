
# Scrapper Supremo — Documentación de cambios

Resumen: implementación inicial de un orquestador de crawling reutilizando los ejemplos `crawl4AI` (1–5). Añade una CLI, fetcher con modo HTTP-only, parser/chunker, deduper y almacenamiento que además escribe los resultados en Markdown.

Archivos principales añadidos:
- File: [crawl4AI-agent-v2/scrapper_supremo/manager.py](crawl4AI-agent-v2/scrapper_supremo/manager.py) — Orquestador principal; métodos: `run_single`, `run_sequential`, `run_sitemap`, `run_recursive`, y `run_urls` (batch).
- File: [crawl4AI-agent-v2/scrapper_supremo/fetcher.py](crawl4AI-agent-v2/scrapper_supremo/fetcher.py) — Wrapper para `AsyncWebCrawler` con modo `http_only` (usa `requests`) para evitar dependencia de Playwright cuando no se necesita render JS.
- File: [crawl4AI-agent-v2/scrapper_supremo/parser.py](crawl4AI-agent-v2/scrapper_supremo/parser.py) — Utilities de chunking por headers con fallback por tamaño.
- File: [crawl4AI-agent-v2/scrapper_supremo/deduper.py](crawl4AI-agent-v2/scrapper_supremo/deduper.py) — Deduplicador SQLite (por defecto usa DB in-memory; inyectable).
- File: [crawl4AI-agent-v2/scrapper_supremo/storage_impl.py](crawl4AI-agent-v2/scrapper_supremo/storage_impl.py) — Adapter de almacenamiento: guarda chunks en SQLite (in-memory por defecto) y opcionalmente escribe un archivo Markdown por URL en `crawl4AI-agent-v2/docs/`.
- File: [crawl4AI-agent-v2/scrapper_supremo/run_cli.py](crawl4AI-agent-v2/scrapper_supremo/run_cli.py) — CLI con selección de método: `single`, `sequential`, `sitemap`, `recursive` y flag `--http-only` y `--concurrency`.
- File: [crawl4AI-agent-v2/tests/test_scrapper_supremo.py](crawl4AI-agent-v2/tests/test_scrapper_supremo.py) — Tests básicos (parser + deduper) — pasan localmente.

Comportamiento de almacenamiento (nuevo):
- Por defecto los chunks se guardan en una base SQLite en memoria y, además, se escribe un archivo Markdown por URL bajo `crawl4AI-agent-v2/docs/`.
- Nombre de fichero: URL saneada (caracteres no válidos reemplazados por `_`). Si el fichero existe, se añade sufijo `_1`, `_2`, ...
- Ruta: `crawl4AI-agent-v2/docs/` (creada automáticamente si falta).

Uso (CLI):
- Ejecutar un URL en modo HTTP-only (no requiere Playwright):
	python "crawl4AI-agent-v2/scrapper_supremo/run_cli.py" --method single --urls https://example.com --concurrency 4 --http-only
- Ejecutar sitemap:
	python "crawl4AI-agent-v2/scrapper_supremo/run_cli.py" --method sitemap --sitemap https://example.com/sitemap.xml --concurrency 8 --http-only
- Ejecutar recursivo:
	python "crawl4AI-agent-v2/scrapper_supremo/run_cli.py" --method recursive --urls https://example.com --max-depth 3 --concurrency 4 --http-only

Requisitos y notas:
- Para usar el modo completo (renderizado JS con Playwright) instale Playwright y los navegadores: `python -m playwright install` y asegúrese de tener `crawl4ai` configurado.
- No hay rutas hardcodeadas: deduper y storage usan por defecto DB en memoria; puede inyectar rutas o adaptadores al crear `ScraperManager`.
- Tests: `python -m pytest -q crawl4AI-agent-v2/tests/test_scrapper_supremo.py` (ya verificados localmente).

Próximos pasos recomendados:
- Integrar adaptador de ChromaDB en `storage_impl.py` para ingestión de embeddings.
- Añadir deduper persistente opcional (fichero SQLite o Redis) y opción de configuración.
- Añadir logging/telemetría más detallada y un resumen por job con métricas.

Contacto: si quieres que implemente alguno de los próximos pasos, indícame qué prefieres y lo implemento.
