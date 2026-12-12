import os
import shutil


def run(config, paths):
    print("--- Running Packager ---")

    version = config["pack_version"]
    dist = paths["dist"]

    shutil.make_archive(os.path.join(dist, f"VaojinCraft-Java-{version}"), "zip", paths["java_dist"])
    print(f"Created: VaojinCraft-Java-{version}.zip")

    bedrock = os.path.join(dist, f"VaojinCraft-Bedrock-{version}")
    shutil.make_archive(bedrock, "zip", paths["bedrock_dist"])
    os.replace(f"{bedrock}.zip", f"{bedrock}.mcpack")
    print(f"Created: VaojinCraft-Bedrock-{version}.mcpack")

    # The servers' Dockerfiles download these and unzip them into their root
    for server in ("paper", "geyser"):
        name = f"VaojinCraft-{server.capitalize()}-{version}"
        shutil.make_archive(os.path.join(dist, name), "zip", os.path.join(paths["server_dist"], server))
        print(f"Created: {name}.zip")

    print("Packaging completed.\n")
