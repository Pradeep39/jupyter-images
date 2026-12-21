"""Runs inside the image with spark-submit in local mode, once per Python: a Python UDF and a pandas UDF, on executors
(Python workers) of the same Python as the driver, the way a notebook and its Spark Connect server pair up."""
import sys

import pandas as pd
from pyspark.sql import SparkSession, functions as F
from pyspark.sql.types import LongType

spark = SparkSession.builder.appName("smoke").getOrCreate()
plus_one = F.udf(lambda x: x + 1, LongType())


@F.pandas_udf(LongType())
def times_two(s: pd.Series) -> pd.Series:
    return s * 2


row = spark.range(0, 1000, 1, 4).select(F.sum(plus_one("id")).alias("a"), F.sum(times_two("id")).alias("b")).collect()[0]
assert (row.a, row.b) == (500500, 999000), row
worker = spark.sparkContext.parallelize([0], 1).map(lambda _: sys.version.split()[0]).collect()[0]
print(f"OK driver {sys.version.split()[0]}, worker {worker}, UDF {row.a}, pandas UDF {row.b}")
spark.stop()
