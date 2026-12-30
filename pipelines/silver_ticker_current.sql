CREATE OR REFRESH STREAMING TABLE silver_ticker_current
COMMENT 'SCD Type 1: one row per ticker, latest values only'
FLOW AUTO CDC
FROM stream(bronze_tickers)
KEYS (ticker)
SEQUENCE BY struct(snapshot_date, file_modified_at)
COLUMNS * EXCEPT (source_file, file_modified_at, ingested_at)
STORED AS SCD TYPE 1;go