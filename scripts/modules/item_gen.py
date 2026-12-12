from core.file_utils import load_json, write_json
from PIL import Image

# Makes, from items.json, everything an item needs besides its texture:
#   - Java: items/<event>/<name>.json and models/item/<event>/<name>.json (a flat item).
#     A file with the same name in java/exclusive wins, for items with their own model.
#   - Bedrock: the icon in textures/item_texture.json
#   - Geyser: the mapping in custom_mappings/vaojincraft.json
#
# items.json: "<event>/<name>": { "name": "...", "base": "paper", "max_stack": 64 }, all optional.
# Without a name, the file name is used: olive_cane -> "Olive Cane".

NAMESPACE = "vaojincraft"
ITEM_TEXTURES = f"assets/{NAMESPACE}/textures/item"
OPTIONS = {"name", "base", "max_stack"}


def run(config, paths):
    print("--- Generating items ---")

    items = load_json(paths.items)
    textures = paths.commons / ITEM_TEXTURES
    _check_every_texture_is_listed(textures, items)

    icons = {}
    mappings = {}  # base item -> its Geyser definitions
    for item, options in items.items():
        event, name = _split_id(item)
        unknown = set(options) - OPTIONS
        if unknown:
            raise ValueError(f"items.json: {item} has unknown options {sorted(unknown)}")
        _check_texture(item, textures / f"{item}.png")

        _write_java_files(paths, item)

        icon = f"{NAMESPACE}_{event}_{name}"
        icons[icon] = {"textures": f"textures/items/{NAMESPACE}/{item}"}

        base = "minecraft:" + options.get("base", "paper").removeprefix("minecraft:")
        mappings.setdefault(base, []).append(_geyser_definition(item, event, name, icon, options))

    _write_bedrock_icons(paths, icons)

    mapping_file = paths.server_dist / "geyser" / "custom_mappings" / f"{NAMESPACE}.json"
    if mapping_file.exists():
        raise FileExistsError(f"{mapping_file.name} is generated from items.json: remove it from server/geyser")
    write_json(mapping_file, {"format_version": 2, "items": mappings})

    print(f"Generated {len(items)} items.\n")


def _split_id(item):
    event, _, name = item.partition("/")
    if not event or not name or "/" in name:
        raise ValueError(f"items.json: '{item}' must be <event>/<name>")
    return event, name


def _check_every_texture_is_listed(textures, items):
    on_disk = {png.relative_to(textures).with_suffix("").as_posix() for png in textures.rglob("*.png")}
    not_listed = on_disk - set(items)
    if not_listed:
        raise ValueError(f"item textures missing from items.json: {sorted(not_listed)}")


def _check_texture(item, png):
    if not png.exists():
        raise FileNotFoundError(f"item {item}: no texture at {png}")

    with Image.open(png) as image:
        alpha = image.convert("RGBA").getchannel("A")
        for value in alpha.getdata():
            if 0 < value < 255:
                raise ValueError(f"item {item}: the texture has semi-transparent pixels, Bedrock shows them as specks")


def _write_java_files(paths, item):
    """The Java item and model files, unless java/exclusive already has them."""
    assets = paths.java_dist / "assets" / NAMESPACE

    model = f"{NAMESPACE}:item/{item}"

    item_file = assets / "items" / f"{item}.json"
    if not item_file.exists():
        write_json(item_file, {"model": {"type": "minecraft:model", "model": model}})

    model_file = assets / "models" / "item" / f"{item}.json"
    if not model_file.exists():
        write_json(model_file, {"parent": "minecraft:item/generated", "textures": {"layer0": model}})


def _geyser_definition(item, event, name, icon, options):
    definition = {
        "type": "definition",
        "model": f"{NAMESPACE}:{item}",
        "bedrock_identifier": f"{NAMESPACE}:{event}_{name}",
        "display_name": options.get("name", name.replace("_", " ").title()),
        "bedrock_options": {"icon": icon, "creative_category": "items"},
    }
    if "max_stack" in options:
        definition["components"] = {"minecraft:max_stack_size": options["max_stack"]}
    return definition


def _write_bedrock_icons(paths, icons):
    """Adds the icons to item_texture.json, keeping what bedrock/exclusive already has in it."""
    texture_file = paths.bedrock_dist / "textures" / "item_texture.json"

    if texture_file.exists():
        atlas = load_json(texture_file)
    else:
        atlas = {"resource_pack_name": "VaojinCraft", "texture_name": "atlas.items", "texture_data": {}}

    already_there = set(atlas["texture_data"]) & set(icons)
    if already_there:
        raise ValueError(f"item_texture.json in bedrock/exclusive already has {sorted(already_there)}")

    atlas["texture_data"].update(icons)
    write_json(texture_file, atlas)
