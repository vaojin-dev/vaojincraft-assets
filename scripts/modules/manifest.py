from core.file_utils import load_json, write_json

# Fills in the templates of Bedrock's manifest.json and Java's pack.mcmeta from config.json.


def run(config, paths):
    print("--- Writing manifest.json and pack.mcmeta ---")

    bedrock = config["bedrock"]
    manifest = load_json(paths.bedrock_templates / "manifest.json")
    manifest["header"]["uuid"] = bedrock["header_uuid"]
    manifest["header"]["version"] = config["bedrock_version"]
    manifest["header"]["min_engine_version"] = bedrock["min_engine_version"]
    for module in manifest["modules"]:
        module["version"] = config["bedrock_version"]
        if module["type"] == "resources":
            module["uuid"] = bedrock["module_uuid"]
    write_json(paths.bedrock_dist / "manifest.json", manifest)

    java = config["java"]
    mcmeta = load_json(paths.java_templates / "pack.mcmeta")
    mcmeta["pack"]["min_format"] = java["min_format"]
    mcmeta["pack"]["max_format"] = java["max_format"]
    write_json(paths.java_dist / "pack.mcmeta", mcmeta)

    print("Done.\n")
