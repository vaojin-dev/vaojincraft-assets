import os

from core.file_utils import load_json, write_json


def run(config, paths):
    print("--- Running Manifest & Meta Injector ---")

    # Bedrock manifest.json
    manifest = load_json(os.path.join(paths["bedrock_templates"], "manifest.json"))
    bedrock = config["bedrock"]
    manifest["header"]["version"] = config["bedrock_version"]
    manifest["header"]["min_engine_version"] = bedrock["min_engine_version"]
    manifest["header"]["uuid"] = bedrock["header_uuid"]
    for module in manifest.get("modules", []):
        module["version"] = config["bedrock_version"]
        if module.get("type") == "resources":
            module["uuid"] = bedrock["module_uuid"]
    write_json(os.path.join(paths["bedrock_dist"], "manifest.json"), manifest)
    print("Injected Bedrock configuration into manifest.json")

    # Java pack.mcmeta
    mcmeta = load_json(os.path.join(paths["java_templates"], "pack.mcmeta"))
    mcmeta["pack"]["min_format"] = config["java"]["min_format"]
    mcmeta["pack"]["max_format"] = config["java"]["max_format"]
    write_json(os.path.join(paths["java_dist"], "pack.mcmeta"), mcmeta)
    print("Injected Java configuration into pack.mcmeta")

    print("Manifest injection completed.\n")
