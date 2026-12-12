import os
import shutil

from core.file_utils import ensure_dir, is_excluded, load_json


def _load_all_mappings(mappings_dir):
    combined = {"files": {}, "directories": {}}
    for filename in sorted(os.listdir(mappings_dir)):
        if filename.endswith(".json"):
            data = load_json(os.path.join(mappings_dir, filename))
            combined["files"].update(data.get("files", {}))
            combined["directories"].update(data.get("directories", {}))
    return combined


def _resolve_bedrock_path(rel_path, mappings):
    if rel_path in mappings["files"]:
        return mappings["files"][rel_path]
    for source_dir, target_dir in mappings["directories"].items():
        if rel_path.startswith(source_dir):
            return target_dir + rel_path[len(source_dir):]
    return None


def _copy(source, target, what):
    """Copies a file, refusing to overwrite one already there: the same file in two places is a mistake."""
    if os.path.exists(target):
        raise FileExistsError(f"{what}: {target} would be overwritten, the file is in two places")
    ensure_dir(os.path.dirname(target))
    shutil.copy2(source, target)


def run(config, paths):
    print("--- Running Static Assets Mapper ---")

    excludes = config.get("global_excludes", [])
    mappings = _load_all_mappings(paths["mappings_dir"])

    for platform, source, target in (
        ("Java", paths["java_exclusive"], paths["java_dist"]),
        ("Bedrock", paths["bedrock_exclusive"], paths["bedrock_dist"]),
    ):
        if os.path.isdir(source):
            shutil.copytree(source, target, dirs_exist_ok=True)
            print(f"Copied {platform} exclusive files.")

    # Server files: copied as they are, the item generator adds the Geyser mappings
    shutil.copytree(paths["server_dir"], paths["server_dist"], ignore=shutil.ignore_patterns(".gitkeep"))
    print("Copied server files.")

    java_copied = 0
    bedrock_copied = 0
    commons_dir = paths["commons_dir"]
    for root, _, files in os.walk(commons_dir):
        for file in files:
            if is_excluded(file, excludes):
                continue
            source = os.path.join(root, file)
            rel_path = os.path.relpath(source, commons_dir).replace("\\", "/")

            _copy(source, os.path.join(paths["java_dist"], rel_path), "commons -> Java")
            java_copied += 1

            bedrock_rel_path = _resolve_bedrock_path(rel_path, mappings)
            if bedrock_rel_path:
                _copy(source, os.path.join(paths["bedrock_dist"], bedrock_rel_path), "commons -> Bedrock")
                bedrock_copied += 1

    print(f"Mapped {java_copied} shared files to Java.")
    print(f"Mapped {bedrock_copied} shared files to Bedrock.")
    print("Mapper execution completed.\n")
