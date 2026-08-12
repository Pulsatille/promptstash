import difflib
from typing import List, Tuple, Optional
from promptstash.models import PromptEntry
from promptstash.store import PromptStore

class PromptSearch:
    """Provides search capabilities for prompts."""

    def __init__(self, store: PromptStore):
        self.store = store

    def search(self, query: str, category: Optional[str] = None, tags: Optional[List[str]] = None, limit: int = 20) -> List[Tuple[PromptEntry, float]]:
        """Search for prompts based on a query."""
        results = []
        prompts = self.store.list_all()

        for entry in prompts:
            if category and entry.category != category:
                continue
            
            if tags:
                if not any(tag in entry.tags for tag in tags):
                    continue

            score = self._score_entry(entry, query)
            if score > 1.0:  # Minimum threshold to filter noise
                results.append((entry, score))

        # Sort by score descending and return top `limit`
        results.sort(key=lambda x: x[1], reverse=True)
        return results[:limit]

    def _score_entry(self, entry: PromptEntry, query: str) -> float:
        """Calculate a relevance score for an entry against a query."""
        score = 0.0
        query_lower = query.lower()

        # Exact substring match bonus
        if query_lower in entry.title.lower():
            score += 2.0
        if query_lower in entry.description.lower():
            score += 2.0
        if query_lower in entry.content.lower():
            score += 2.0
        if any(query_lower in tag.lower() for tag in entry.tags):
            score += 2.0

        # Fuzzy match weights
        score += self._fuzzy_match(entry.title, query) * 3.0
        score += self._fuzzy_match(entry.description, query) * 2.0
        score += self._fuzzy_match(entry.content, query) * 1.0

        for tag in entry.tags:
            score += self._fuzzy_match(tag, query) * 2.5

        return score

    def _fuzzy_match(self, text: str, query: str) -> float:
        """Perform fuzzy matching between text and query."""
        if not text:
            return 0.0
        return difflib.SequenceMatcher(None, query.lower(), text.lower()).ratio()
