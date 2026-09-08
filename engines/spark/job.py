"""Spark adapter: renders PySpark from AST; submits via spark-submit when available."""
from services.pipeline import generators
def render(ast): return generators.to_pyspark(ast)
SUBMIT = "spark-submit --master $SPARK_MASTER jobs/etl.py"
