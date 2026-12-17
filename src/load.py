import time
from pathlib import Path

from pyspark.sql import functions as F

from wiki import HDFS, spark

FILES = Path("/work/data/filtered/main")
API = "file:///work/data/api/"
HOURLY_MONTHS = ["202501", "202509"]
DEVICES = ["desktop", "mobile-web", "mobile-app"]


def read_files(days):
    parts = F.split("value", " ")
    size = F.size(parts)
    name = F.regexp_extract(F.input_file_name(), r"(\d{8})\.txt", 1)
    return (
        spark.read.text([f"file://{FILES}/{day}.txt.bz2" for day in days])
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
        rows.select("date", "title", "page_id", "access", F.explode(F.expr("regexp_extract_all(hours, '[A-Z][0-9]+', 0)")).alias("pair"))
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


def saved_days(name):
    path = spark._jvm.org.apache.hadoop.fs.Path(f"{HDFS}{name}/date=*")
    folders = path.getFileSystem(spark._jsc.hadoopConfiguration()).globStatus(path)
    return {folder.getPath().getName()[5:].replace("-", "") for folder in folders}


def add_days(name, days, make_table):
    new = sorted(set(days) - saved_days(name))
    if not new:
        print(name, "уже в HDFS")
        return
    start = time.time()
    make_table(read_files(new)).write.mode("append").partitionBy("date").parquet(HDFS + name)
    print(name, "добавлено дней:", len(new), "за", round(time.time() - start), "с", flush=True)


days = [file.name[:8] for file in FILES.glob("*.bz2")]
add_days("daily", days, lambda rows: rows.drop("hours"))
add_days("hourly", [day for day in days if day[:6] in HOURLY_MONTHS], make_hourly)

tables = {
    "api_daily": read_totals("daily"),
    "api_monthly": read_totals("monthly"),
    "api_top": read_top(),
    "api_article": read_articles(),
}
for name, table in tables.items():
    table.write.mode("overwrite").parquet(HDFS + name)
print("таблицы API записаны")
