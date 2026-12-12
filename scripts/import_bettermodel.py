"""
Copies the pack BetterModel generates (build.zip) into java/exclusive/assets/bettermodel/.
Run it after changing a model or updating BetterModel (with use-obfuscation: false):

    uv run scripts/import_bettermodel.py ../vaojincraft-plugin/run/plugins/BetterModel/build.zip
"""

import shutil
import sys
import zipfile
from pathlib import Path

TARGET = Path(__file__).resolve().parents[1] / "java" / "exclusive" / "assets" / "bettermodel"
PREFIX = "assets/bettermodel/"


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(1)

    with zipfile.ZipFile(sys.argv[1]) as pack:
        names = pack.namelist()

        # Anything outside assets/bettermodel would be lost: better to stop and look
        others = {name.split("/")[1] for name in names if name.startswith("assets/") and not name.startswith(PREFIX)}
        if others:
            print(f"ERROR: the pack has assets outside the bettermodel namespace: {sorted(others)}")
            sys.exit(1)

        files = [name for name in names if name.startswith(PREFIX) and not name.endswith("/")]
        shutil.rmtree(TARGET, ignore_errors=True)
        for name in files:
            target = TARGET / name.removeprefix(PREFIX)
            target.parent.mkdir(parents=True, exist_ok=True)
            with pack.open(name) as source, open(target, "wb") as output:
                shutil.copyfileobj(source, output)

    print(f"Imported {len(files)} files into java/exclusive/assets/bettermodel/")


if __name__ == "__main__":
    main()
