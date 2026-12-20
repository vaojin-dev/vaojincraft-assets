# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow==12.2.0"]
# ///
# Run with: uv run scripts/build.py (uv sets up Python and Pillow by itself)
import shutil
import sys
import traceback

from core import version
from core.file_utils import load_json
from core.paths import Paths
from modules import mapper, item_gen, lang_gen, glyph_gen, sound_gen, manifest, dependencies, packs, packager

# In this order: later steps add to what the earlier ones copied
STEPS = [mapper, item_gen, lang_gen, glyph_gen, sound_gen, manifest, dependencies, packs, packager]


def main():
    paths = Paths()

    try:
        config = load_json(paths.config)
        config["pack_version"], config["bedrock_version"] = version.resolve()
        print(f"Building version {config['pack_version']} (Bedrock {config['bedrock_version']})\n")

        shutil.rmtree(paths.dist, ignore_errors=True)
        paths.java_dist.mkdir(parents=True)
        paths.bedrock_dist.mkdir(parents=True)

        for step in STEPS:
            step.run(config, paths)
    except Exception as error:
        traceback.print_exc()
        print(f"\nBUILD FAILED: {error}")
        sys.exit(1)

    print(f"Build completed: the packs are in {paths.dist}")


if __name__ == "__main__":
    main()
