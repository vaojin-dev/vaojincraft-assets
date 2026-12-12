import json
import os
import re
import urllib.request

from core.file_utils import load_json, write_json, write_text

# Makes one language file for every language the game has, from the templates in lang_source/.
# In the templates, {{global.key}} is the same text in every language and {{localized.key}} is
# translated (falling back to en_us), both from lang_source/i18n.json.

PLACEHOLDER = re.compile(r"\{\{(global|localized)\.([^{}]+)\}\}")


def run(config, paths):
    print("--- Generating languages ---")

    java_languages = _java_languages(config["java"]["assets_version"])
    bedrock_languages = _bedrock_languages(config["bedrock"]["assets_version"])

    texts = load_json(paths.lang_source / "i18n.json")
    java_template = _without_comments((paths.lang_source / "java" / "java.json").read_text(encoding="utf-8"))
    bedrock_template = (paths.lang_source / "bedrock" / "bedrock.lang").read_text(encoding="utf-8")

    java_folder = paths.java_dist / "assets" / "minecraft" / "lang"
    for language in java_languages:
        text = _fill(java_template, texts, language, _escape_for_json)
        try:
            json.loads(text)
        except json.JSONDecodeError as error:
            raise ValueError(f"java.json is not valid JSON once filled ({language}): {error}") from error
        write_text(java_folder / f"{language}.json", text)

    bedrock_folder = paths.bedrock_dist / "texts"
    for language in bedrock_languages:
        text = _fill(bedrock_template, texts, language, _check_for_lang)
        write_text(bedrock_folder / f"{language}.lang", text)
    write_json(bedrock_folder / "languages.json", bedrock_languages)

    print(f"Generated {len(java_languages)} Java and {len(bedrock_languages)} Bedrock languages.\n")


def _java_languages(game_version):
    url = (
        "https://api.github.com/repos/InventivetalentDev/minecraft-assets/contents/assets/minecraft/lang"
        f"?ref={game_version}"
    )
    languages = []
    for file in _download_json(url):
        name = file["name"]
        if name.endswith(".json") and not name.startswith("_") and name != "deprecated.json":
            languages.append(name.removesuffix(".json"))

    if "en_us" not in languages:
        raise RuntimeError(f"the Java language list from {url} has no en_us")
    return languages


def _bedrock_languages(game_version):
    url = f"https://raw.githubusercontent.com/Mojang/bedrock-samples/{game_version}/resource_pack/texts/languages.json"
    languages = _download_json(url)

    if "en_US" not in languages:
        raise RuntimeError(f"the Bedrock language list from {url} has no en_US")
    return languages


def _download_json(url):
    """Any error stops the build: a pack with English only would look fine and be wrong."""
    headers = {"User-Agent": "vaojincraft-assets-build"}

    # In CI: without a token GitHub allows 60 requests an hour per IP, shared by every runner
    token = os.environ.get("GITHUB_TOKEN")
    if token and url.startswith("https://api.github.com/"):
        headers["Authorization"] = f"Bearer {token}"

    request = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.load(response)
    except Exception as error:
        raise RuntimeError(f"cannot download the language list from {url}: {error}") from error


def _without_comments(template):
    """Lines starting with // are notes (e.g. keys switched off): not valid JSON, so they go."""
    lines = template.splitlines()
    return "\n".join(line for line in lines if not line.lstrip().startswith("//"))


def _fill(template, texts, language, prepare):
    """Replaces the placeholders with the texts of a language. prepare() makes a text fit the file format."""

    def replace(match):
        scope, key = match.groups()

        if scope == "global":
            if key not in texts["global"]:
                raise KeyError(f"i18n.json has no global.{key}")
            return prepare(texts["global"][key])

        translations = texts["localized"].get(key)
        if translations is None:
            raise KeyError(f"i18n.json has no localized.{key}")
        if "en_us" not in translations:
            raise KeyError(f"i18n.json: localized.{key} has no en_us")
        return prepare(translations.get(language.lower(), translations["en_us"]))

    return PLACEHOLDER.sub(replace, template)


def _escape_for_json(text):
    # json.dumps adds the escapes (\" \\ \n...) and the quotes around: the template has its own
    return json.dumps(text, ensure_ascii=False)[1:-1]


def _check_for_lang(text):
    if "\n" in text:
        raise ValueError(f"i18n.json: Bedrock .lang texts can't have line breaks: {text!r}")
    return text
