import json
import os


def ensure_dir(directory_path):
    os.makedirs(directory_path, exist_ok=True)


def load_json(filepath):
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Missing JSON file: {filepath}")
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def write_json(filepath, data):
    ensure_dir(os.path.dirname(filepath))
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)


def read_file(filepath):
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Missing file: {filepath}")
    with open(filepath, "r", encoding="utf-8") as f:
        return f.read()


def write_file(filepath, content):
    ensure_dir(os.path.dirname(filepath))
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)


def is_excluded(filename, excludes):
    """True if the file name ends with one of config.json's global_excludes (case ignored)."""
    filename = filename.lower()
    return any(filename.endswith(ending.lower()) for ending in excludes)
