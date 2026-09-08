"""Production PySpark ETL: Iceberg bronze -> quarantine split -> silver -> gold agg."""
from pyspark.sql import SparkSession, functions as F
def run(bronze="bronze.orders", silver="silver.orders", quarantine="quarantine.orders"):
    spark = SparkSession.builder.appName("atlas-etl").getOrCreate()
    df = spark.read.format("iceberg").load(bronze)
    bad = df.filter(F.col("customer_id").isNull() | (F.col("amount") < 0))
    good = df.subtract(bad)
    bad.writeTo(quarantine).using("iceberg").createOrReplace()
    good.dropDuplicates().writeTo(silver).using("iceberg").createOrReplace()
    return {"in": df.count(), "quarantined": bad.count()}
