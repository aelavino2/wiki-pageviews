import time

from pyspark.sql import functions as F

from wiki import HDFS, spark

FILES = "file:///work/data/filtered/main/*.bz2"
API = "file:///work/data/api/"
HOURLY_MONTHS = ["2025-01", "2025-09"]
DEVICES = ["desktop", "mobile-web", "mobile-app"]


def read_files():
    parts = F.split("value", " ")
    size = F.size(parts)
    name = F.regexp_extract(F.input_file_name(), r"(\d{8})\.txt", 1)
    return (
        spark.read.text(FILES)
        .select(
            F.to_date(name, "yyyyMMdd").alias("date"),
            parts[1].alias("title"),
            F.coalesce(F.when(size == 6, parts[2]).cast("int"), F.lit(0)).alias("page_id"),
            F.element_at(parts, -3).alias("access"),
            F.element_at(parts, -2).cast("int").alias("views"),
            F.element_at(parts, -1).alias("hours"),
            size.alias("size"),
        )
        .where(F.col("size").isin(5, 6) & F.col("access").isin(DEVICES) & F.col("views").isNotNull())
        .drop("size")
    )


def make_hourly(rows):
    return (
        rows.where(F.date_format("date", "yyyy-MM").isin(HOURLY_MONTHS))
        .select("date", "title", "page_id", "access", F.explode(F.expr("regexp_extract_all(hours, '[A-Z][0-9]+', 0)")).alias("pair"))
        .select("date", "title", "page_id", "access", (F.ascii("pair") - 65).alias("hour"), F.substring("pair", 2, 10).cast("int").alias("views"))
    )


def read_totals(folder):
    items = spark.read.json(f"{API}{folder}/*.json", multiLine=True).select(F.explode("items").alias("i"))
    date = F.to_date(F.substring("i.timestamp", 1, 8), "yyyyMMdd").alias("date")
    return items.select(date, "i.access", "i.agent", "i.views")


def read_top():
    items = spark.read.json(API + "top/*.json", multiLine=True).select(F.explode("items").alias("i"))
    date = F.to_date(F.concat_ws("-", "i.year", "i.month", "i.day")).alias("date")
    return items.select(date, F.explode("i.articles").alias("a")).select("date", "a.rank", F.col("a.article").alias("title"), "a.views")


def read_articles():
    rows = spark.read.schema("title string, views map<string, int>").json(API + "articles/ru.wikipedia-all-access.jsonl")
    return rows.select("title", F.explode("views").alias("date", "views")).withColumn("date", F.to_date("date", "yyyyMMdd"))


def is_saved(name):
    path = spark._jvm.org.apache.hadoop.fs.Path(f"{HDFS}{name}/_SUCCESS")
    return path.getFileSystem(spark._jsc.hadoopConfiguration()).exists(path)


def save(name, table, by_date=False):
    if is_saved(name):
        print(name, "уже в HDFS")
        return
    start = time.time()
    writer = table.write.mode("overwrite")
    if by_date:
        writer = writer.partitionBy("date")
    writer.parquet(HDFS + name)
    print(name, "записана за", round(time.time() - start), "с", flush=True)


rows = read_files()
save("daily", rows.drop("hours"), by_date=True)
save("hourly", make_hourly(rows), by_date=True)
save("api_daily", read_totals("daily"))
save("api_monthly", read_totals("monthly"))
save("api_top", read_top())
save("api_article", read_articles())
