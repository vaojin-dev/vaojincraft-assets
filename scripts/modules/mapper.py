import shutil
from pathlib import Path

from core.file_utils import is_excluded, load_json

# Copies the source files into the packs:
#   - java/exclusive and bedrock/exclusive as they are;
#   - commons into the Java pack, and into the Bedrock pack where java_to_bedrock.json says;
#   - server/ into dist/server (the item generator adds the Geyser mappings there).


def run(config, paths):
    print("--- Copying files ---")

    shutil.copytree(paths.java_exclusive, paths.java_dist, dirs_exist_ok=True)
    shutil.copytree(paths.bedrock_exclusive, paths.bedrock_dist, dirs_exist_ok=True)
    shutil.copytree(paths.server, paths.server_dist, ignore=shutil.ignore_patterns(".gitkeep"))

    excludes = config.get("global_excludes", [])
    to_bedrock = load_json(paths.java_to_bedrock)
    java_count = 0
    bedrock_count = 0

    for source in sorted(paths.commons.rglob("*")):
        if not source.is_file() or is_excluded(source.name, excludes):
            continue

        java_path = source.relative_to(paths.commons).as_posix()
        _copy(source, paths.java_dist / java_path)
        java_count += 1

        bedrock_path = _bedrock_path(java_path, to_bedrock)
        if bedrock_path is not None:
            _copy(source, paths.bedrock_dist / bedrock_path)
            bedrock_count += 1

    print(f"Copied {java_count} shared files to Java and {bedrock_count} to Bedrock.\n")


def _bedrock_path(java_path, to_bedrock):
    """Where a commons file goes in the Bedrock pack, or None if Bedrock doesn't need it."""
    if java_path in to_bedrock["files"]:
        return to_bedrock["files"][java_path]

    for java_folder, bedrock_folder in to_bedrock["directories"].items():
        if java_path.startswith(java_folder):
            return bedrock_folder + java_path.removeprefix(java_folder)

    return None


def _copy(source: Path, target: Path):
    """Copies a file. The same file coming from two places is a mistake, so it never overwrites."""
    if target.exists():
        raise FileExistsError(f"{target} comes from two places (one is {source})")
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)
