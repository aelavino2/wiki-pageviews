import subprocess
import zipfile
from pathlib import Path

URL = "https://github.com/aelavino2/wiki-pageviews/releases/download/data-v1/"
ARCHIVES = {"wiki-pageviews-data.zip": "20250113", "wiki-pageviews-data-2.zip": "20250210"}


def download(name, day):
    archive = Path("data") / name
    if Path(f"data/filtered/main/{day}.txt.bz2").exists() and not archive.exists():
        print(name, "уже скачан")
        return
    if not zipfile.is_zipfile(archive):
        print("Скачивание", name, flush=True)
        subprocess.run(["curl", "-fL", "-C", "-", "--retry", "10", "-o", archive, URL + name], check=True)
    print("Распаковка", name, flush=True)
    with zipfile.ZipFile(archive) as files:
        files.extractall()
    archive.unlink()


for name, day in ARCHIVES.items():
    download(name, day)
