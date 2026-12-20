import io
import zipfile

from core.file_utils import download, is_excluded

# Merges other packs into ours: config.json's "dependencies", direct links to a .zip or .mcpack.
# They only add the files we don't have: where both have one, ours stays. For a pack that players can
# turn off, see packs.py.


def run(config, paths):
    print("--- Merging dependencies ---")

    dependencies = config["dependencies"]
    for url in dependencies["java"]:
        _extract(url, paths.java_dist, config)
    for url in dependencies["bedrock"]:
        _extract(url, paths.bedrock_dist, config)

    print(f"Merged {len(dependencies['java'])} Java and {len(dependencies['bedrock'])} Bedrock packs.\n")


def _extract(url, target, config):
    print(url)
    with zipfile.ZipFile(io.BytesIO(download(url))) as pack:
        for file in pack.infolist():
            excluded = is_excluded(file.filename, config.get("global_excludes", []))
            if not excluded and not (target / file.filename).exists():
                pack.extract(file, target)
