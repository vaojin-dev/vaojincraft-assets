from core.file_utils import load_json, write_json

# Makes Bedrock's sound_definitions.json from the Java assets/vaojincraft/sounds.json.
# Bedrock-only options on a sound (Java ignores them):
#   "bedrock_category": the sound category, "neutral" if missing
#   "bedrock_3d": false   the player hears it as is, not from a place in the world

NAMESPACE = "vaojincraft"


def run(config, paths):
    print("--- Generating Bedrock sounds ---")

    java_file = paths.java_exclusive / "assets" / NAMESPACE / "sounds.json"
    if not java_file.exists():
        print("No custom Java sounds.json: nothing to do.\n")
        return

    definitions = {}
    for event, options in load_json(java_file).items():
        positional = options.get("bedrock_3d", True)
        definitions[f"{NAMESPACE}:{event}"] = {
            "category": options.get("bedrock_category", "neutral"),
            "sounds": [_bedrock_sound(sound, positional) for sound in options.get("sounds", [])],
        }

    # The format version is the game version without the build number: v1.26.60.5 -> 1.26.60
    game_version = config["bedrock"]["assets_version"].removeprefix("v")
    format_version = ".".join(game_version.split(".")[:3])

    write_json(
        paths.bedrock_dist / "sounds" / "sound_definitions.json",
        {"format_version": format_version, "sound_definitions": definitions},
    )
    print(f"Generated {len(definitions)} Bedrock sounds.\n")


def _bedrock_sound(sound, positional):
    # In Java a sound is either a file name or an object with the name and its options
    if isinstance(sound, str):
        sound = {"name": sound}
    if sound.get("type") == "event":
        raise ValueError(f"sound {sound['name']}: Bedrock doesn't support 'event' references")

    bedrock = {"name": _bedrock_file(sound["name"])}
    for option in ("volume", "pitch", "stream"):
        if option in sound:
            bedrock[option] = sound[option]
    if not positional:
        bedrock["is3D"] = False
    return bedrock


def _bedrock_file(name):
    """Java sound file -> Bedrock path: "vaojincraft:xmas2026/x" -> "sounds/vaojincraft/xmas2026/x"."""
    namespace, _, path = name.rpartition(":")
    if namespace in ("", "minecraft"):
        return f"sounds/{path}"
    return f"sounds/{namespace}/{path}"
