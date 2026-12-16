import subprocess
import zipfile
from pathlib import Path

URL = "https://github.com/aelavino2/wiki-pageviews/releases/download/data-v1/wiki-pageviews-data.zip"
FOLDER = Path("data/filtered/main")
ARCHIVE = Path("data/wiki-pageviews-data.zip")
DAYS = 51


def download():
    if len(list(FOLDER.glob("*.bz2"))) >= DAYS and not ARCHIVE.exists():
        print("Данные уже скачаны")
        return
    if not zipfile.is_zipfile(ARCHIVE):
        print("Скачивание, 1,4 ГБ")
        subprocess.run(["curl", "-fL", "-C", "-", "--retry", "10", "-o", ARCHIVE, URL], check=True)
    print("Распаковка")
    with zipfile.ZipFile(ARCHIVE) as archive:
        archive.extractall()
    ARCHIVE.unlink()


if __name__ == "__main__":
    download()
