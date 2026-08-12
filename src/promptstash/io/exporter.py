"""
PromptStash Exporter — Export prompts to various file formats.
"""

import json
from typing import List, Optional

import yaml

from ..models import PromptEntry, Collection


class PromptExporter:
    """Export prompts to various file formats."""

    @staticmethod
    def to_yaml(prompts: List[PromptEntry], filepath: Optional[str] = None) -> str:
        """Export prompts to YAML format.

        Args:
            prompts: List of PromptEntry objects to export.
            filepath: Optional file path to write to. If None, returns the YAML string.

        Returns:
            YAML string representation.
        """
        collection = Collection(
            name="PromptStash Export",
            description="Exported prompt collection",
            prompts=prompts,
        )
        output = yaml.safe_dump(
            collection.to_dict(),
            sort_keys=False,
            allow_unicode=True,
            default_flow_style=False,
        )

        if filepath:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(output)

        return output

    @staticmethod
    def to_json(prompts: List[PromptEntry], filepath: Optional[str] = None) -> str:
        """Export prompts to JSON format.

        Args:
            prompts: List of PromptEntry objects to export.
            filepath: Optional file path to write to. If None, returns the JSON string.

        Returns:
            JSON string representation.
        """
        collection = Collection(
            name="PromptStash Export",
            description="Exported prompt collection",
            prompts=prompts,
        )
        output = json.dumps(collection.to_dict(), indent=2, ensure_ascii=False)

        if filepath:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(output)

        return output

    @staticmethod
    def to_markdown(prompt: PromptEntry, filepath: Optional[str] = None) -> str:
        """Export a single prompt to Markdown with YAML front matter.

        Args:
            prompt: PromptEntry to export.
            filepath: Optional file path to write to. If None, returns the Markdown string.

        Returns:
            Markdown string with YAML front matter.
        """
        front_matter = {
            "id": prompt.id,
            "title": prompt.title,
            "category": prompt.category,
            "tags": prompt.tags,
            "description": prompt.description,
            "author": prompt.author,
            "created_at": prompt.created_at,
            "updated_at": prompt.updated_at,
        }

        # Remove empty fields
        front_matter = {k: v for k, v in front_matter.items() if v}

        if prompt.variables:
            front_matter["variables"] = prompt.variables

        fm_str = yaml.safe_dump(front_matter, sort_keys=False, allow_unicode=True).strip()
        output = f"---\n{fm_str}\n---\n\n{prompt.content}\n"

        if filepath:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(output)

        return output
