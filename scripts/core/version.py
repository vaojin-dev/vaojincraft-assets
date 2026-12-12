import os
import re
from datetime import datetime, timezone


def resolve():
    """
    The pack's version, from the PACK_VERSION environment variable (CI sets it from the tag). 
    Without it, the build is a dev build.

    Returns (name, bedrock_version):
    - name goes into the file names: "X.Z.Y", or "dev";
    - bedrock_version goes into the Bedrock manifest. Bedrock clients keep a pack cached until its
      version changes, so a dev build uses the build time, [0, YYMMDD, HHMMSS]: every build is new.
    """
    version = os.environ.get("PACK_VERSION", "").strip().removeprefix("v")

    if not version:
        now = datetime.now(timezone.utc)
        date = int(now.strftime("%y%m%d"))
        time = int(now.strftime("%H%M%S"))
        return "dev", [0, date, time]

    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError(f"PACK_VERSION must look like X.Z.Y, got '{version}'")

    major, minor, patch = version.split(".")
    return version, [int(major), int(minor), int(patch)]
