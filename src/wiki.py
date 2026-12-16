from pyspark.sql import SparkSession

HDFS = "hdfs://namenode/wiki/"
TABLES = ["daily", "hourly", "api_daily", "api_monthly", "api_top", "api_article"]

spark = SparkSession.builder.appName("wiki").getOrCreate()
sql = spark.sql


def open_tables():
    for name in TABLES:
        spark.read.parquet(HDFS + name).createOrReplaceTempView(name)
