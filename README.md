# Просмотры Википедии как индикатор общественного интереса

Курсовой проект по дисциплине "Наука о данных и аналитика больших объемов информации". КРСУ, группа ПИМ-26, 2026 год.

Набор данных: просмотры статей русской Википедии за 93 дня, 220,1 млн строк, 17,7 ГБ текста. Хранение в HDFS, обработка в Apache Spark, запуск в Docker.

## Запуск

Нужны Docker Desktop, 16 ГБ памяти и 20 ГБ свободного места.

1. Скачать проект: `git clone https://github.com/aelavino2/wiki-pageviews.git`
2. Запустить Docker Desktop.
3. Запустить `start.bat`. Он соберет контейнеры, скачает данные и загрузит их в HDFS. Первый запуск занимает 25-40 минут, это зависит от интернета. Дальше около минуты.

Откроется показ набора данных: http://localhost:8888/lab/tree/show.ipynb. Состояние HDFS: http://localhost:9870.

Остановить: `stop.bat`. Данные сохраняются.

Обновить: `git pull` и снова `start.bat`. Скачаются и добавятся только новые дни.

## Файлы

| Файл | Что делает |
|:---|:---|
| `src/collect.py` | скачивает день с сайта Wikimedia и оставляет русский раздел |
| `src/download.py` | скачивает готовый набор |
| `src/load.py` | разбирает строки и записывает таблицы в HDFS, добавляет только новые дни |
| `src/check.py` | сверяет число строк и просмотров |
| `src/wiki.py` | подключение к Spark и таблицам |
| `show.ipynb` | показ набора данных |
| `analysis` | 10 задач анализа |
| `docs` | основа отчета |

## Таблицы

| Таблица | Поля |
|:---|:---|
| `daily` | date, title, page_id, access, views |
| `hourly` | date, title, page_id, access, hour, views |
| `api_daily`, `api_monthly` | date, access, agent, views |
| `api_top` | date, rank, title, views |
| `api_article` | title, date, views |

## Работа над задачей

```
git checkout -b task-01
git add analysis/task_1_hours.ipynb
git commit -m "Задача 1"
git push -u origin task-01
```

После этого открыть Pull request на GitHub.

Время расчета показывает `%%time` в первой строке ячейки. Перед следующей задачей закройте предыдущую: Kernel > Shut Down Kernel, иначе не хватит памяти.
