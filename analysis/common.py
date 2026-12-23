"""Общие функции для ноутбуков анализа: фильтр служебных страниц, замер скорости, стиль графиков."""
import time
import warnings
from contextlib import contextmanager

import matplotlib.pyplot as plt
import pandas as pd

from wiki import HDFS, spark

warnings.filterwarnings("ignore", category=FutureWarning)

# Служебные пространства имен русской Википедии. Названия фильмов с двоеточием сюда не попадают.
NAMESPACES = (
    "Служебная|Википедия|Категория|Файл|Шаблон|Участник|Участница|Проект|Портал|Справка"
    "|Модуль|MediaWiki|Инкубатор|Арбитраж|Обсуждение[^:]*"
)
ARTICLES = f"title NOT IN ('-', 'Заглавная_страница') AND NOT title RLIKE '^({NAMESPACES}):'"

BLUE, ORANGE, AQUA, YELLOW = "#257de0", "#f47230", "#00b894", "#f2a600"
GRAY = "#666666"

plt.rcParams.update({
    "figure.figsize": (10, 4.5), "figure.dpi": 110, "font.size": 10,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
    "axes.edgecolor": "#c2c2c2", "grid.color": "#e7e7e7", "grid.linewidth": 0.7, "axes.axisbelow": True,
    "text.color": "#191919", "axes.labelcolor": "#666666", "xtick.color": "#666666", "ytick.color": "#666666",
    "axes.titlelocation": "left", "axes.titlesize": 11, "lines.linewidth": 2, "legend.frameon": False,
})

MEASURE = {}


def size_mb(pattern):
    """Размер таблицы или ее разделов в HDFS, МБ."""
    path = spark._jvm.org.apache.hadoop.fs.Path(HDFS + pattern)
    fs = path.getFileSystem(spark._jsc.hadoopConfiguration())
    return sum(fs.getContentSummary(s.getPath()).getLength() for s in fs.globStatus(path)) / 1024 ** 2


@contextmanager
def measure():
    """Время расчета, с."""
    start = time.time()
    yield
    MEASURE["time"] = time.time() - start


def report(rows, pattern):
    """Строка для таблицы 6 отчета: объем, время, скорость."""
    seconds, mb = MEASURE["time"], size_mb(pattern)
    return pd.DataFrame([{
        "строк на входе": f"{rows:,}".replace(",", " "), "МБ в HDFS": round(mb, 2), "время, с": round(seconds, 1),
        "строк/с": f"{rows / seconds:,.0f}".replace(",", " "), "МБ/с": round(mb / seconds, 2),
    }])
