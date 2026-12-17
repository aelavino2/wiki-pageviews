from wiki import open_tables, sql

EXPECTED = {
    "дней": ("SELECT count(DISTINCT date) FROM daily", 93),
    "строк в daily": ("SELECT count(*) FROM daily", 220104441),
    "просмотров в daily": ("SELECT sum(views) FROM daily", 2430163682),
    "строк в hourly": ("SELECT count(*) FROM hourly", 132762675),
    "статей в api_article": ("SELECT count(DISTINCT title) FROM api_article", 500),
}

open_tables()
for name, (query, expected) in EXPECTED.items():
    value = sql(query).first()[0]
    print(name, value, "верно" if value == expected else f"ошибка, должно быть {expected}")
