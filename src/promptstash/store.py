"""
Storage engine for PromptStash.
"""

import os
import json
import yaml
import re
import datetime
from pathlib import Path
from typing import List, Dict, Optional, Any
from .models import PromptEntry

class PromptStore:
    """Manages storage of prompts in the filesystem."""
    
    def __init__(self, base_dir: Optional[str] = None):
        """Initialize the store with a base directory."""
        if base_dir:
            self.base_dir = Path(base_dir)
        else:
            self.base_dir = Path.home() / '.promptstash'
        
        self.prompts_dir = self.base_dir / 'prompts'
        self.index_file = self.base_dir / 'index.json'
        
        self._ensure_dirs()
        self._index: Dict[str, Dict[str, Any]] = {}
        self._load_index()

    def _ensure_dirs(self) -> None:
        """Ensure necessary directories exist."""
        self.prompts_dir.mkdir(parents=True, exist_ok=True)

    def _load_index(self) -> None:
        """Load index from disk or rebuild if missing."""
        if self.index_file.exists():
            try:
                with open(self.index_file, 'r', encoding='utf-8') as f:
                    self._index = json.load(f)
            except json.JSONDecodeError:
                self.rebuild_index()
        else:
            self.rebuild_index()

    def _save_index(self) -> None:
        """Save index to disk."""
        with open(self.index_file, 'w', encoding='utf-8') as f:
            json.dump(self._index, f, indent=2)

    def _slugify(self, text: str) -> str:
        """Convert text to a safe slug."""
        text = text.lower()
        text = re.sub(r'[^a-z0-9]+', '-', text)
        return text.strip('-')
        
    def _get_file_path(self, category: str, id: str) -> Path:
        """Get the file path for a prompt."""
        return self.prompts_dir / self._slugify(category) / f"{id}.yaml"

    def rebuild_index(self) -> None:
        """Rebuild the index from YAML files."""
        self._index = {}
        if not self.prompts_dir.exists():
            self._save_index()
            return
            
        for filepath in self.prompts_dir.rglob('*.yaml'):
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = yaml.safe_load(f)
                    if data and 'id' in data:
                        entry = PromptEntry.from_dict(data)
                        self._index[entry.id] = {
                            'title': entry.title,
                            'category': entry.category,
                            'tags': entry.tags,
                            'description': entry.description,
                            'filepath': str(filepath)
                        }
            except Exception:
                pass # Skip invalid files during rebuild
        self._save_index()

    def add(self, entry: PromptEntry, overwrite: bool = False) -> None:
        """Add a new prompt to the store."""
        if not entry.id:
            entry.id = self._slugify(entry.title)
            
        entry.validate()
        
        if not overwrite and entry.id in self._index:
            raise ValueError(f"Prompt with ID '{entry.id}' already exists.")
            
        # Update timestamps
        now = datetime.datetime.now(datetime.timezone.utc).isoformat()
        if not overwrite:
            entry.created_at = now
        entry.updated_at = now
            
        filepath = self._get_file_path(entry.category, entry.id)
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            yaml.safe_dump(entry.to_dict(), f, sort_keys=False)
            
        self._index[entry.id] = {
            'title': entry.title,
            'category': entry.category,
            'tags': entry.tags,
            'description': entry.description,
            'filepath': str(filepath)
        }
        self._save_index()

    def get(self, id: str) -> Optional[PromptEntry]:
        """Get a prompt by ID."""
        if id not in self._index:
            return None
            
        filepath = Path(self._index[id]['filepath'])
        if not filepath.exists():
            return None
            
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)
                return PromptEntry.from_dict(data)
        except Exception:
            return None

    def update(self, entry: PromptEntry) -> None:
        """Update an existing prompt."""
        if entry.id not in self._index:
            raise ValueError(f"Prompt with ID '{entry.id}' does not exist.")
        
        old_filepath = Path(self._index[entry.id]['filepath'])
        new_filepath = self._get_file_path(entry.category, entry.id)
        
        if old_filepath != new_filepath:
            old_filepath.unlink(missing_ok=True)
            
        self.add(entry, overwrite=True)

    def delete(self, id: str) -> bool:
        """Delete a prompt by ID."""
        if id not in self._index:
            return False
            
        filepath = Path(self._index[id]['filepath'])
        filepath.unlink(missing_ok=True)
        
        del self._index[id]
        self._save_index()
        return True

    def list_all(self) -> List[PromptEntry]:
        """List all prompts."""
        prompts = []
        for id in self._index:
            entry = self.get(id)
            if entry:
                prompts.append(entry)
        return prompts

    def list_by_category(self, category: str) -> List[PromptEntry]:
        """List prompts in a specific category."""
        return [self.get(id) for id, data in self._index.items() if data['category'] == category and self.get(id)]

    def list_by_tag(self, tag: str) -> List[PromptEntry]:
        """List prompts with a specific tag."""
        return [self.get(id) for id, data in self._index.items() if tag in data['tags'] and self.get(id)]
