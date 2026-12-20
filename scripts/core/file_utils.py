import json
import urllib.request
from pathlib import Path


def load_json(path: Path):
    if not path.exists():
        raise FileNotFoundError(f"missing file: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=4), encoding="utf-8")


def write_text(path: Path, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def is_excluded(name: str, excludes: list[str]) -> bool:
    """True if the file name ends with one of config.json's global_excludes (case ignored)."""
    name = name.lower()
    return any(name.endswith(ending.lower()) for ending in excludes)


def download(url: str) -> bytes:
    """The file at the URL. Any error stops the build."""
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read()
