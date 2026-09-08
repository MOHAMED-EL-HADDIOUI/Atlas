"""Spark adapter: build spark-submit for heavy batch; engine advisor decides (never blind Spark)."""
from __future__ import annotations
def build(app_py, master="spark://spark:7077", conf=None):
    c = " ".join(f"--conf {k}={v}" for k, v in (conf or {}).items())
    return f"spark-submit --master {master} {c} {app_py}"
def etl_template(src, dst):
    return f"""from pyspark.sql import SparkSession
spark = SparkSession.builder.appName("atlas").getOrCreate()
df = spark.read.format("iceberg").load("{src}")
df.dropDuplicates().writeTo("{dst}").using("iceberg").createOrReplace()
"""
