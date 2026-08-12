"""
PromptStash Importer — Import prompts from various file formats.
"""

import json
import re
from pathlib import Path
from typing import List

import yaml

from ..models import PromptEntry, Collection


class PromptImporter:
    """Import prompts from various file formats."""

    @staticmethod
    def from_yaml(filepath: str) -> List[PromptEntry]:
        """Import prompts from a YAML file.

        Supports both single prompt format and collection format:
        - Single: a dict with prompt fields
        - Collection: a dict with 'prompts' list or 'name'/'description' fields
        - List: a list of prompt dicts
        """
        with open(filepath, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)

        if data is None:
            return []

        # Collection format (has 'prompts' key)
        if isinstance(data, dict) and "prompts" in data:
            collection = Collection.from_dict(data)
            return collection.prompts

        # List of prompts
        if isinstance(data, list):
            return [PromptEntry.from_dict(item) for item in data if isinstance(item, dict)]

        # Single prompt
        if isinstance(data, dict) and "id" in data:
            return [PromptEntry.from_dict(data)]

        return []

    @staticmethod
    def from_json(filepath: str) -> List[PromptEntry]:
        """Import prompts from a JSON file.

        Supports the same formats as YAML (single, collection, list).
        """
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)

        if isinstance(data, dict) and "prompts" in data:
            collection = Collection.from_dict(data)
            return collection.prompts

        if isinstance(data, list):
            return [PromptEntry.from_dict(item) for item in data if isinstance(item, dict)]

        if isinstance(data, dict) and "id" in data:
            return [PromptEntry.from_dict(data)]

        return []

    @staticmethod
    def from_markdown(filepath: str) -> PromptEntry:
        """Import a single prompt from a Markdown file with YAML front matter.

        Expected format:
        ---
        id: my-prompt
        title: My Prompt
        category: general
        tags: [tag1, tag2]
        ---
        Prompt content here...
        """
        with open(filepath, "r", encoding="utf-8") as f:
            text = f.read()

        # Parse YAML front matter
        front_matter_pattern = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)
        match = front_matter_pattern.match(text)

        if match:
            front_matter = yaml.safe_load(match.group(1))
            content = text[match.end():].strip()
        else:
            # No front matter — use filename as title
            front_matter = {}
            content = text.strip()

        stem = Path(filepath).stem
        return PromptEntry(
            id=front_matter.get("id", stem),
            title=front_matter.get("title", stem.replace("-", " ").replace("_", " ").title()),
            content=content,
            category=front_matter.get("category", "general"),
            tags=front_matter.get("tags", []),
            variables=front_matter.get("variables", []),
            description=front_matter.get("description", ""),
            author=front_matter.get("author", ""),
        )

    @staticmethod
    def from_directory(dirpath: str) -> List[PromptEntry]:
        """Import all prompts from a directory (YAML, JSON, and Markdown files)."""
        entries: List[PromptEntry] = []
        path = Path(dirpath)

        for fp in sorted(path.rglob("*")):
            if fp.is_file():
                try:
                    if fp.suffix in (".yaml", ".yml"):
                        entries.extend(PromptImporter.from_yaml(str(fp)))
                    elif fp.suffix == ".json":
                        entries.extend(PromptImporter.from_json(str(fp)))
                    elif fp.suffix == ".md":
                        entries.append(PromptImporter.from_markdown(str(fp)))
                except Exception:
                    pass  # Skip invalid files

        return entries
