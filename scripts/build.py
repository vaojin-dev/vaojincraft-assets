# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow==12.2.0"]
# ///
# Run with: uv run scripts/build.py (uv sets up Python and Pillow by itself)
import os
import shutil
import sys
import traceback

from core import version
from core.file_utils import load_json
from modules import mapper, item_gen, lang_gen, glyph_gen, sound_gen, manifest, packager

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))


def main():
    print("Starting VaojinCraft Pack Build Process...\n")

    dist = os.path.join(ROOT, "dist")
    paths = {
        "root": ROOT,
        "commons_dir": os.path.join(ROOT, "commons"),
        "lang_source_dir": os.path.join(ROOT, "lang_source"),
        "java_templates": os.path.join(ROOT, "java", "templates"),
        "java_exclusive": os.path.join(ROOT, "java", "exclusive"),
        "bedrock_templates": os.path.join(ROOT, "bedrock", "templates"),
        "bedrock_exclusive": os.path.join(ROOT, "bedrock", "exclusive"),
        "mappings_dir": os.path.join(ROOT, "scripts", "mappings"),
        "items_file": os.path.join(ROOT, "items.json"),
        "server_dir": os.path.join(ROOT, "server"),
        "dist": dist,
        "java_dist": os.path.join(dist, "java"),
        "bedrock_dist": os.path.join(dist, "bedrock"),
        # The server files, ready to zip (and used as they are by the plugin's test server)
        "server_dist": os.path.join(dist, "server"),
    }

    try:
        config = load_json(os.path.join(ROOT, "config.json"))
        config["pack_version"], config["bedrock_version"] = version.resolve()
        print(f"Pack version: {config['pack_version']} (Bedrock {config['bedrock_version']})\n")

        print("Cleaning up old distribution folder...")
        shutil.rmtree(dist, ignore_errors=True)
        os.makedirs(paths["java_dist"])
        os.makedirs(paths["bedrock_dist"])
        print("Cleanup completed.\n")

        mapper.run(config, paths)
        item_gen.run(config, paths)
        lang_gen.run(config, paths)
        glyph_gen.run(config, paths)
        sound_gen.run(config, paths)
        manifest.run(config, paths)
        packager.run(config, paths)
    except Exception as e:
        traceback.print_exc()
        print(f"\nBUILD FAILED: {e}")
        sys.exit(1)

    print("=========================================")
    print("Build completed successfully!")
    print("Packages are ready in the /dist directory.")
    print("=========================================")


if __name__ == "__main__":
    main()
