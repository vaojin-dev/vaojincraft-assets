from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class Paths:
    """Every folder and file the build reads from or writes to."""

    def __init__(self, root: Path = ROOT):
        # Sources
        self.commons = root / "commons"
        self.java_exclusive = root / "java" / "exclusive"
        self.java_templates = root / "java" / "templates"
        self.bedrock_exclusive = root / "bedrock" / "exclusive"
        self.bedrock_templates = root / "bedrock" / "templates"
        self.bedrock_packs = root / "bedrock" / "packs"
        self.lang_source = root / "lang_source"
        self.server = root / "server"
        self.items = root / "items.json"
        self.packs = root / "packs.json"
        self.config = root / "config.json"
        self.java_to_bedrock = root / "scripts" / "mappings" / "java_to_bedrock.json"

        # Output: the packs' contents, then zipped next to them
        self.dist = root / "dist"
        self.java_dist = self.dist / "java"
        self.bedrock_dist = self.dist / "bedrock"
        self.server_dist = self.dist / "server"
