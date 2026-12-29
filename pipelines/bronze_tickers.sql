CREATE OR REFRESH STREAMING TABLE bronze_tickers
COMMENT 'Raw ticker rows from Massive: one row per ticker per landed file'
AS
SELECT
  t.*,
  meta.file_path AS source_file,
  meta.file_modification_time AS file_modified_at,
  current_timestamp() AS ingested_at
FROM (
  SELECT
    explode(results) AS t,
    _metadata AS meta
  FROM STREAM read_files(
    '/Volumes/workspace/stocks/raw/massive/tickers/',
    format => 'json',
    pathGlobFilter => 'page_*.json'
  )
);