import os

from core.file_utils import ensure_dir, load_json, write_json

# Generates Bedrock's sound_definitions.json from the Java assets/vaojincraft/sounds.json.
# Bedrock-only options on a sound (ignored by Java):
#   "bedrock_category": sound category, default "neutral"
#   "bedrock_3d": false  -> not positional, otherwise Bedrock plays it in the world

NAMESPACE = "vaojincraft"
JAVA_SOUNDS = f"assets/{NAMESPACE}/sounds.json"
BEDROCK_SOUNDS = "sounds/sound_definitions.json"


def _bedrock_file(name):
    """Java sound file -> Bedrock path: "vaojincraft:xmas2026/x" -> "sounds/vaojincraft/xmas2026/x"."""
    namespace, _, path = name.rpartition(":")
    if namespace in ("", "minecraft"):
        return "sounds/" + path
    return f"sounds/{namespace}/{path}"


def _bedrock_sound(entry, positional=True):
    if isinstance(entry, str):
        entry = {"name": entry}
    sound = {"name": _bedrock_file(entry["name"])}
    for key in ("volume", "pitch", "stream"):
        if key in entry:
            sound[key] = entry[key]
    if not positional:
        sound["is3D"] = False
    if entry.get("type") == "event":
        raise ValueError(f"sound {entry['name']}: 'event' references are not supported for Bedrock")
    return sound


def run(config, paths):
    print("--- Running Sound Definitions Generator ---")

    java_sounds_path = os.path.join(paths["java_exclusive"], JAVA_SOUNDS)
    if not os.path.exists(java_sounds_path):
        print("No custom Java sounds.json: nothing to do.\n")
        return

    java_sounds = load_json(java_sounds_path)
    definitions = {}
    for event, data in java_sounds.items():
        definitions[f"{NAMESPACE}:{event}"] = {
            "category": data.get("bedrock_category", "neutral"),
            "sounds": [_bedrock_sound(entry, data.get("bedrock_3d", True)) for entry in data.get("sounds", [])],
        }

    target = os.path.join(paths["bedrock_dist"], BEDROCK_SOUNDS)
    ensure_dir(os.path.dirname(target))
    bedrock_version = config["bedrock"]["assets_version"].removeprefix("v")
    format_version = ".".join(bedrock_version.split(".")[:3])
    write_json(target, {"format_version": format_version, "sound_definitions": definitions})
    print(f"Generated {len(definitions)} Bedrock sound definitions.\n")
