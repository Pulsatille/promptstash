"""
PromptStash - A lightweight CLI tool and library for managing AI prompts.
"""

__version__ = '0.1.0'

from .models import PromptEntry, Collection
from .store import PromptStore
from .search import PromptSearch
from .template import PromptTemplate

__all__ = [
    '__version__',
    'PromptEntry',
    'Collection',
    'PromptStore',
    'PromptSearch',
    'PromptTemplate',
]
