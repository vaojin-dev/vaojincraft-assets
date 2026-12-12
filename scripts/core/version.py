import os
import re
from datetime import datetime, timezone


def resolve():
    """
    The pack's version, from the PACK_VERSION environment variable (set by the GitHub workflow
    from the tag). Without it the build is a dev build.

    Returns (label, bedrock_version):
    - label goes into the file names: "X.Z.Y", or "dev";
    - bedrock_version goes into the Bedrock manifest. Bedrock clients keep a pack cached until its
      version changes, so dev builds get one from the build time ([0, YYMMDD, HHMMSS]): every
      build is a new version.
    """
    version = os.environ.get("PACK_VERSION", "").strip().removeprefix("v")
    if not version:
        now = datetime.now(timezone.utc)
        return "dev", [0, int(now.strftime("%y%m%d")), int(now.strftime("%H%M%S"))]
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError(f"PACK_VERSION must look like X.Z.Y, got '{version}'")
    return version, [int(part) for part in version.split(".")]
