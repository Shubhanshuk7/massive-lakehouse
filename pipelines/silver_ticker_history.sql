CREATE OR REFRESH STREAMING TABLE silver_ticker_history
COMMENT 'SCD Type 2: full history of ticker attribute changes'
FLOW AUTO CDC
FROM stream(bronze_tickers)
KEYS (ticker)
SEQUENCE BY snapshot_date
COLUMNS * EXCEPT (source_file, file_modified_at, ingested_at)
STORED AS SCD TYPE 2
TRACK HISTORY ON * EXCEPT (snapshot_date, last_updated_utc);