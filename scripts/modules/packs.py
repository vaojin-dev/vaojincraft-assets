import hashlib
import io
import re
import shutil
import zipfile

from core.file_utils import download, load_json, write_json

# The optional packs (packs.json): separate from ours, and players can turn them off with /packs.
#
# The servers read packs.json from the main branch: this checks it, and puts a copy in
# the Paper and Geyser zips for when GitHub can't be reached. A Bedrock pack can be a folder in
# bedrock/packs instead of a link: it's zipped into Geyser's files, so it needs a release.
#
# Our own Java pack is in Paper's main-pack.json and always on.

RELEASES = "https://github.com/vaojin-dev/vaojincraft-assets/releases/download"


def run(config, paths):
    print("--- Optional packs ---")

    packs = load_json(paths.packs)
    geyser_folder = paths.server_dist / "geyser" / "extensions" / "vaojincraft"
    built = set()

    for pack_id, pack in packs.items():
        _check_entry(pack_id, pack)
        for url in pack.get("java", []):
            _check_pack(url, download(url), "pack.mcmeta")
        for file in pack.get("bedrock", []):
            if file.startswith("https://"):
                _check_pack(file, download(file), "manifest.json")
            elif file not in built:
                _build_bedrock(file, config, paths, geyser_folder)
                built.add(file)
        print(f"{pack_id}: {'enabled' if pack['enabled'] else 'disabled'}")

    write_json(paths.server_dist / "paper" / "plugins" / "VaojinCraft" / "packs.json", packs)
    write_json(geyser_folder / "packs.json", packs)
    print()


def add_main(config, paths, java_pack):
    """Our Java pack, as players will download it from the release. A dev build has no release."""
    version = config["pack_version"]
    if version == "dev":
        return
    file = {"url": f"{RELEASES}/v{version}/{java_pack.name}", "sha1": hashlib.sha1(java_pack.read_bytes()).hexdigest()}
    write_json(paths.server_dist / "paper" / "plugins" / "VaojinCraft" / "main-pack.json", file)


def _check_entry(pack_id, pack):
    """The same rules as the plugin's PackList: a file it refuses must not get to the servers."""
    if not re.fullmatch("[a-z0-9_]+", pack_id):
        raise ValueError(f"packs.json, {pack_id}: only a-z, 0-9 and _ in the id")
    if not isinstance(pack.get("name"), str) or not isinstance(pack.get("enabled"), bool):
        raise ValueError(f'packs.json, {pack_id}: needs "name" and "enabled" (true or false)')
    if unknown := pack.keys() - {"name", "enabled", "java", "bedrock"}:
        raise ValueError(f"packs.json, {pack_id}: unknown {', '.join(sorted(unknown))}")


def _build_bedrock(file, config, paths, geyser_folder):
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


def _check_pack(url, content, required):
    with zipfile.ZipFile(io.BytesIO(content)) as pack:
        if required not in pack.namelist():
            raise ValueError(f"{url} is not a pack: no {required} in it")
