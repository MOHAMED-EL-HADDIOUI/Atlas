SET execution.checkpointing.interval = 15s;
SET execution.checkpointing.mode = EXACTLY_ONCE;
SET 'state.checkpoints.dir' = 'file:///tmp/flink-checkpoints';
SET parallelism.default = 1;

CREATE TABLE src (
  order_id INT,
  customer_id STRING,
  amount DOUBLE,
  event_time TIMESTAMP_LTZ(3),
  WATERMARK FOR event_time AS event_time - INTERVAL '5' SECOND
) WITH ('connector' = 'datagen', 'rows-per-second' = '100', 'number-of-rows' = '30000',
  'fields.order_id.kind' = 'sequence', 'fields.order_id.start' = '1', 'fields.order_id.end' = '30000',
  'fields.amount.kind' = 'random', 'fields.amount.min' = '-10', 'fields.amount.max' = '100');

CREATE TABLE silver_out (
  order_id INT,
  customer_id STRING,
  amount DOUBLE
) WITH ('connector' = 'filesystem', 'path' = 'file:///tmp/flink-silver', 'format' = 'csv');

INSERT INTO silver_out SELECT order_id, customer_id, amount FROM src WHERE amount >= 0;
