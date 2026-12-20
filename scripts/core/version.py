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
      version changes, so a dev build uses the build time, [0, days since 1970, seconds of the day / 2]:
      every build is new, and each number stays under 65536, the most Bedrock seems to accept.
    """
    version = os.environ.get("PACK_VERSION", "").strip().removeprefix("v")

    if not version:
        now = datetime.now(timezone.utc)
        days, seconds = divmod(int(now.timestamp()), 24 * 60 * 60)
        return "dev", [0, days, seconds // 2]

    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError(f"PACK_VERSION must look like X.Z.Y, got '{version}'")

    major, minor, patch = version.split(".")
    return version, [int(major), int(minor), int(patch)]
