import bz2
import sys
import urllib.request
from pathlib import Path

URL = "https://dumps.wikimedia.org/other/pageview_complete/{0}/{0}-{1}/pageviews-{0}{1}{2}-user.bz2"
FOLDER = Path("data/filtered/main")


def collect(date):
    year, month, day = date.split("-")
    result = FOLDER / f"{year}{month}{day}.txt.bz2"
    part = result.with_suffix(".part")
    request = urllib.request.Request(URL.format(year, month, day), headers={"User-Agent": "student-coursework/1.0"})
    with urllib.request.urlopen(request) as response, bz2.open(response) as source, bz2.open(part, "wb") as target:
        for line in source:
            if line.startswith(b"ru.wikipedia "):
                target.write(line)
    part.replace(result)
    print(date, "готово")


FOLDER.mkdir(parents=True, exist_ok=True)
for date in sys.argv[1:]:
    collect(date)
