import os

from core.file_utils import load_json, write_json
from PIL import Image

# Generates, from items.json, everything an item needs besides its texture:
#   - Java: items/<event>/<name>.json and models/item/<event>/<name>.json (a flat item).
#     A file of the same name in java/exclusive wins, for items with a custom model.
#   - Bedrock: the icon in textures/item_texture.json
#   - Geyser: the mapping in server/geyser/custom_mappings/vaojincraft.json
#
# items.json: "<event>/<name>": { "name": "...", "base": "paper", "max_stack": 64 }, all optional.
# Without a name the item's file name is used: olive_cane -> "Olive Cane".

NAMESPACE = "vaojincraft"
TEXTURES = f"assets/{NAMESPACE}/textures/item"
KNOWN_KEYS = {"name", "base", "max_stack"}


def _check_texture(item, path):
    if not os.path.exists(path):
        raise FileNotFoundError(f"item {item}: texture missing at {path}")
    with Image.open(path) as image:
        alpha = image.convert("RGBA").getchannel("A")
        if any(0 < a < 255 for a in alpha.getdata()):
            raise ValueError(f"item {item}: the texture has semi-transparent pixels, Bedrock shows them as specks")


def _textures_on_disk(commons_dir):
    folder = os.path.join(commons_dir, TEXTURES)
    found = set()
    for root, _, files in os.walk(folder):
        for file in files:
            if file.endswith(".png"):
                rel = os.path.relpath(os.path.join(root, file), folder).replace("\\", "/")
                found.add(rel.removesuffix(".png"))
    return found


def _write_if_missing(path, data):
    if not os.path.exists(path):
        write_json(path, data)


def run(config, paths):
    print("--- Running Item Generator ---")

    items = load_json(paths["items_file"])

    without_entry = _textures_on_disk(paths["commons_dir"]) - set(items)
    if without_entry:
        raise ValueError(f"item textures without an entry in items.json: {sorted(without_entry)}")

    icons = {}
    mappings = {}
    for item, options in items.items():
        event, slash, name = item.partition("/")
        if not slash or not event or not name or "/" in name:
            raise ValueError(f"items.json: '{item}' must be <event>/<name>")
        unknown = set(options) - KNOWN_KEYS
        if unknown:
            raise ValueError(f"items.json: '{item}' has unknown keys {sorted(unknown)}")
        _check_texture(item, os.path.join(paths["commons_dir"], TEXTURES, f"{item}.png"))

        java_assets = os.path.join(paths["java_dist"], "assets", NAMESPACE)
        _write_if_missing(
            os.path.join(java_assets, "items", f"{item}.json"),
            {"model": {"type": "minecraft:model", "model": f"{NAMESPACE}:item/{item}"}},
        )
        _write_if_missing(
            os.path.join(java_assets, "models", "item", f"{item}.json"),
            {"parent": "minecraft:item/generated", "textures": {"layer0": f"{NAMESPACE}:item/{item}"}},
        )

        icon = f"{NAMESPACE}_{event}_{name}"
        icons[icon] = {"textures": f"textures/items/{NAMESPACE}/{item}"}

        mapping = {
            "type": "definition",
            "model": f"{NAMESPACE}:{item}",
            "bedrock_identifier": f"{NAMESPACE}:{event}_{name}",
            "display_name": options.get("name", name.replace("_", " ").title()),
            "bedrock_options": {"icon": icon, "creative_category": "items"},
        }
        if "max_stack" in options:
            mapping["components"] = {"minecraft:max_stack_size": options["max_stack"]}
        base = "minecraft:" + options.get("base", "paper").removeprefix("minecraft:")
        mappings.setdefault(base, []).append(mapping)

    # Bedrock icons, merged with an item_texture.json from bedrock/exclusive if there is one
    texture_file = os.path.join(paths["bedrock_dist"], "textures", "item_texture.json")
    if os.path.exists(texture_file):
        atlas = load_json(texture_file)
    else:
        atlas = {"resource_pack_name": "VaojinCraft", "texture_name": "atlas.items", "texture_data": {}}
    clash = set(atlas["texture_data"]) & set(icons)
    if clash:
        raise ValueError(f"item_texture.json in bedrock/exclusive already has {sorted(clash)}")
    atlas["texture_data"].update(icons)
    write_json(texture_file, atlas)

    mapping_file = os.path.join(paths["server_dist"], "geyser", "custom_mappings", f"{NAMESPACE}.json")
    if os.path.exists(mapping_file):
        raise FileExistsError(f"{mapping_file} is generated from items.json: remove it from server/geyser")
    write_json(mapping_file, {"format_version": 2, "items": mappings})

    print(f"Generated {len(items)} items (Java models, Bedrock icons, Geyser mappings).\n")
