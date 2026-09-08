"""Flink streaming job template: Kafka -> windowed transform -> Iceberg sink.
Backpressure native via Flink; lag exposed via consumer metrics."""
TEMPLATE = """
CREATE TABLE src (
  `order_id` INT, `customer_id` STRING, `amount` DOUBLE, `event_time` TIMESTAMP_LTZ(3),
  WATERMARK FOR event_time AS event_time - INTERVAL '30' SECOND
) WITH ('connector'='kafka','topic'='{topic}','properties.bootstrap.servers'='{broker}',
        'format'='debezium-json','scan.startup.mode'='latest-offset');
CREATE TABLE silver WITH ('connector'='iceberg','catalog-name'='atlas','table-name'='silver.{table}')
  AS SELECT * FROM src WHERE amount >= 0;
INSERT INTO silver SELECT * FROM src WHERE amount >= 0;
-- invalid rows -> quarantine.{table} via side output in DataStream API (see README)
"""
def render(topic, table, broker="kafka:9092"): return TEMPLATE.format(topic=topic, table=table, broker=broker)
WINDOWS = ["TUMBLE(event_time, INTERVAL '1' HOUR)", "HOP(event_time, INTERVAL '5' MINUTE, INTERVAL '1' HOUR)"]
