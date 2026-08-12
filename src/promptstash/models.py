"""
Data models for PromptStash.
"""

from dataclasses import dataclass, field, asdict
from typing import List, Dict, Any, Optional
import datetime
import re

@dataclass
class PromptEntry:
    """Represents a single prompt entry."""
    id: str
    title: str
    content: str
    category: str = 'general'
    tags: List[str] = field(default_factory=list)
    variables: List[Dict[str, Any]] = field(default_factory=list)
    description: str = ''
    author: str = ''
    created_at: str = field(default_factory=lambda: datetime.datetime.now(datetime.timezone.utc).isoformat())
    updated_at: str = field(default_factory=lambda: datetime.datetime.now(datetime.timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        """Serialize to dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'PromptEntry':
        """Deserialize from dictionary."""
        return cls(**data)

    def validate(self) -> None:
        """Validate the prompt entry fields."""
        if not self.id or not re.match(r'^[a-z0-9_-]+$', self.id):
            raise ValueError(f"Invalid ID: '{self.id}'. Must contain only lowercase letters, numbers, dashes, and underscores.")
        if not self.title:
            raise ValueError("Title is required.")
        if not self.content:
            raise ValueError("Content is required.")

@dataclass
class Collection:
    """Represents a collection of prompts."""
    name: str
    description: str
    prompts: List[PromptEntry] = field(default_factory=list)
    version: str = '1.0'

    def to_dict(self) -> Dict[str, Any]:
        """Serialize to dictionary."""
        return {
            'name': self.name,
            'description': self.description,
            'version': self.version,
            'prompts': [p.to_dict() for p in self.prompts]
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Collection':
        """Deserialize from dictionary."""
        prompts_data = data.get('prompts', [])
        prompts = [PromptEntry.from_dict(p) for p in prompts_data]
        return cls(
            name=data['name'],
            description=data['description'],
            prompts=prompts,
            version=data.get('version', '1.0')
        )
