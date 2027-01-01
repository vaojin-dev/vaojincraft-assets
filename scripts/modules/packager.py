import shutil

from modules import packs

# Zips the packs and the server files into dist/. The servers' Dockerfiles download
# VaojinCraft-Paper and VaojinCraft-Geyser and unzip them into their root folder.


def run(config, paths):
    print("--- Zipping ---")

    version = config["pack_version"]

    java_pack = paths.dist / f"VaojinCraft-Java-{version}.zip"
    _zip(paths.java_dist, java_pack)
    packs.add_main(config, paths, java_pack)  # before the Paper zip, which has main-pack.json in it
    _zip(paths.bedrock_dist, paths.dist / f"VaojinCraft-Bedrock-{version}.mcpack")
    _zip(paths.server_dist / "paper", paths.dist / f"VaojinCraft-Paper-{version}.zip")
    _zip(paths.server_dist / "geyser", paths.dist / f"VaojinCraft-Geyser-{version}.zip")

    print()


def _zip(folder, target):
    # make_archive always adds ".zip" to the name: the .mcpack is renamed after
    archive = shutil.make_archive(str(target.with_suffix("")), "zip", folder)
    shutil.move(archive, target)
    print(f"Created {target.name}")
