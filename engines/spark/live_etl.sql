CREATE TEMPORARY VIEW bronze USING csv OPTIONS (path '/data/orders.csv', header 'true', inferSchema 'true');
CACHE TABLE bronze;
SELECT count(*) AS n_in FROM bronze;
CREATE TABLE silver USING parquet LOCATION '/data/silver' AS SELECT * FROM bronze WHERE amount >= 0 AND customer_id IS NOT NULL;
CREATE TABLE quarantine USING parquet LOCATION '/data/quarantine' AS SELECT *, 'RANGE(amount<0)_OR_NULL_KEY' AS error_reason FROM bronze WHERE amount < 0 OR customer_id IS NULL;
SELECT (SELECT count(*) FROM silver) AS n_out, (SELECT count(*) FROM quarantine) AS n_bad;
