import hashlib
import io
import shutil
import zipfile
from datetime import datetime

from core.file_utils import download, load_json, write_json

# The optional packs (packs.json): separate from ours, sent between two dates, and players can turn
# them off with /packs. Writes packs.json for the Paper plugin and for the Geyser extension.
#
# A Java pack is a direct link: players download it from there. A Bedrock pack is a direct link, or
# the name of a folder in bedrock/packs, which is zipped next to Geyser's packs.json.
#
# Our own Java pack goes first in Paper's list, without dates: always on.

RELEASES = "https://github.com/vaojin-dev/vaojincraft-assets/releases/download"


def run(config, paths):
    print("--- Optional packs ---")

    java = {}
    bedrock = {}
    geyser_folder = paths.server_dist / "geyser" / "extensions" / "vaojincraft"

    for pack_id, pack in load_json(paths.packs).items():
        _check_dates(pack_id, pack)
        shared = {key: pack[key] for key in ("name", "start", "end")}
        java[pack_id] = shared | {"files": [_java_file(url) for url in pack["java"]]}
        bedrock[pack_id] = shared | {"files": [_bedrock_file(file, config, paths, geyser_folder) for file in pack["bedrock"]]}
        print(f"{pack_id}: {pack['start']} -> {pack['end']}")

    write_json(paths.server_dist / "paper" / "plugins" / "VaojinCraft" / "packs.json", java)
    write_json(geyser_folder / "packs.json", bedrock)
    print()


def add_main(config, paths, java_pack):
    """Our Java pack, as players will download it from the release. A dev build has no release."""
    version = config["pack_version"]
    if version == "dev":
        return
    file = {"url": f"{RELEASES}/v{version}/{java_pack.name}", "sha1": hashlib.sha1(java_pack.read_bytes()).hexdigest()}
    packs = paths.server_dist / "paper" / "plugins" / "VaojinCraft" / "packs.json"
    write_json(packs, {"main": {"name": "VaojinCraft", "files": [file]}} | load_json(packs))


def _check_dates(pack_id, pack):
    start = datetime.fromisoformat(pack["start"])
    end = datetime.fromisoformat(pack["end"])
    if start.tzinfo is None or end.tzinfo is None:
        raise ValueError(f"packs.json, {pack_id}: dates need an offset, like 2027-01-11T04:00:00+01:00")
    if end <= start:
        raise ValueError(f"packs.json, {pack_id}: end must be after start")


def _java_file(url):
    """The link and its SHA-1: the game keeps the file until the SHA-1 changes."""
    content = download(url)
    _check_pack(url, content, "pack.mcmeta")
    return {"url": url, "sha1": hashlib.sha1(content).hexdigest()}


def _bedrock_file(file, config, paths, geyser_folder):
    if file.startswith("https://"):
        _check_pack(file, download(file), "manifest.json")
        return file

    built = paths.dist / "packs" / file
    shutil.copytree(paths.bedrock_packs / file, built)

    # Like our main pack: a new version at every release, or players keep the old one
    manifest = load_json(built / "manifest.json")
    manifest["header"]["version"] = config["bedrock_version"]
    for module in manifest["modules"]:
        module["version"] = config["bedrock_version"]
    write_json(built / "manifest.json", manifest)

    geyser_folder.mkdir(parents=True, exist_ok=True)
    archive = shutil.make_archive(str(built), "zip", built)
    shutil.move(archive, geyser_folder / f"{file}.mcpack")
    return f"{file}.mcpack"


def _check_pack(url, content, required):
    with zipfile.ZipFile(io.BytesIO(content)) as pack:
        if required not in pack.namelist():
            raise ValueError(f"{url} is not a pack: no {required} in it")
