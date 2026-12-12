import json
import os
import re
import urllib.request

from core.file_utils import load_json, read_file, write_file, write_json

PLACEHOLDER = re.compile(r"\{\{(global|localized)\.([^{}]+)\}\}")


def _fetch_json(url):
    """Any error stops the build: a pack with only English would look fine and be wrong."""
    headers = {"User-Agent": "vaojincraft-assets-build"}
    token = os.environ.get("GITHUB_TOKEN")
    if token and url.startswith("https://api.github.com/"):
        # In CI: without it GitHub allows 60 requests an hour per IP, shared by every runner
        headers["Authorization"] = f"Bearer {token}"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as response:
            return json.loads(response.read().decode("utf-8"))
    except Exception as e:
        raise RuntimeError(f"cannot download the language list from {url}: {e}") from e


def _java_languages(version):
    url = f"https://api.github.com/repos/InventivetalentDev/minecraft-assets/contents/assets/minecraft/lang?ref={version}"
    files = _fetch_json(url)
    languages = [
        f["name"].removesuffix(".json")
        for f in files
        if f["name"].endswith(".json") and not f["name"].startswith("_") and f["name"] != "deprecated.json"
    ]
    if "en_us" not in languages:
        raise RuntimeError(f"the Java language list from {url} has no en_us")
    return languages


def _bedrock_languages(version):
    url = f"https://raw.githubusercontent.com/Mojang/bedrock-samples/{version}/resource_pack/texts/languages.json"
    languages = _fetch_json(url)
    if "en_US" not in languages:
        raise RuntimeError(f"the Bedrock language list from {url} has no en_US")
    return languages


def _fill(template, glossary, lang, escape):
    def replace(match):
        scope, key = match.group(1), match.group(2)
        if scope == "global":
            if key not in glossary.get("global", {}):
                raise KeyError(f"i18n.json: no global.{key}")
            value = glossary["global"][key]
        else:
            translations = glossary.get("localized", {}).get(key)
            if translations is None:
                raise KeyError(f"i18n.json: no localized.{key}")
            if "en_us" not in translations:
                raise KeyError(f"i18n.json: localized.{key} has no en_us")
            value = translations.get(lang.lower(), translations["en_us"])
        return escape(value)

    return PLACEHOLDER.sub(replace, template)


def _json_escape(value):
    return json.dumps(value, ensure_ascii=False)[1:-1]


def _lang_escape(value):
    if "\n" in value:
        raise ValueError(f"i18n.json: Bedrock .lang values can't have line breaks: {value!r}")
    return value


def run(config, paths):
    print("--- Running Language Generator ---")

    java_targets = _java_languages(config["java"]["assets_version"])
    bedrock_targets = _bedrock_languages(config["bedrock"]["assets_version"])

    source = paths["lang_source_dir"]
    glossary = load_json(os.path.join(source, "i18n.json"))
    # Lines starting with // are notes (e.g. keys switched off): not valid JSON, so they are dropped
    java_template = "\n".join(
        line for line in read_file(os.path.join(source, "java", "java.json")).splitlines()
        if not line.lstrip().startswith("//")
    )
    bedrock_template = read_file(os.path.join(source, "bedrock", "bedrock.lang"))

    java_out = os.path.join(paths["java_dist"], "assets", "minecraft", "lang")
    bedrock_out = os.path.join(paths["bedrock_dist"], "texts")

    print(f"Generating {len(java_targets)} Java languages...")
    for lang in java_targets:
        text = _fill(java_template, glossary, lang, _json_escape)
        try:
            json.loads(text)
        except json.JSONDecodeError as e:
            raise ValueError(f"lang_source/java/java.json is not valid JSON once filled ({lang}): {e}") from e
        write_file(os.path.join(java_out, f"{lang}.json"), text)

    print(f"Generating {len(bedrock_targets)} Bedrock languages...")
    for lang in bedrock_targets:
        write_file(os.path.join(bedrock_out, f"{lang}.lang"), _fill(bedrock_template, glossary, lang, _lang_escape))

    write_json(os.path.join(bedrock_out, "languages.json"), bedrock_targets)

    print("Language generation completed.\n")
