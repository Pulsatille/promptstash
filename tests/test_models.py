import sys
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from promptstash.models import PromptEntry, Collection


def test_create_prompt_entry():
    entry = PromptEntry(id="test-1", title="Test 1", content="Content")
    assert entry.id == "test-1"
    assert entry.title == "Test 1"
    assert entry.content == "Content"
    assert entry.category == "general"
    assert entry.tags == []


def test_prompt_entry_to_dict():
    entry = PromptEntry(id="test-1", title="Test 1", content="Content", tags=["tag1"])
    data = entry.to_dict()
    assert data["id"] == "test-1"
    assert data["title"] == "Test 1"
    assert data["content"] == "Content"
    assert data["tags"] == ["tag1"]
    assert "created_at" in data


def test_prompt_entry_from_dict():
    data = {
        "id": "test-1",
        "title": "Test 1",
        "content": "Content",
        "category": "default",
        "tags": ["t1", "t2"],
        "variables": [],
        "description": "Desc",
        "author": "User",
        "created_at": "2023-01-01T00:00:00",
        "updated_at": "2023-01-01T00:00:00"
    }
    entry = PromptEntry.from_dict(data)
    assert entry.id == "test-1"
    assert entry.title == "Test 1"
    assert entry.tags == ["t1", "t2"]


def test_prompt_entry_validation_empty_id():
    entry = PromptEntry(id="", title="T", content="C")
    with pytest.raises(ValueError):
        entry.validate()


def test_prompt_entry_validation_invalid_id():
    entry = PromptEntry(id="test space", title="T", content="C")
    with pytest.raises(ValueError):
        entry.validate()


def test_prompt_entry_validation_empty_title():
    entry = PromptEntry(id="test", title="", content="C")
    with pytest.raises(ValueError):
        entry.validate()


def test_collection_create():
    collection = Collection(name="Col 1", description="Desc")
    assert collection.name == "Col 1"
    assert collection.description == "Desc"
    assert collection.prompts == []
    assert collection.version == "1.0"


def test_collection_serialization():
    entry = PromptEntry(id="p1", title="P1", content="C1")
    collection = Collection(name="Col 1", description="Desc", prompts=[entry])
    data = collection.to_dict()
    assert data["name"] == "Col 1"
    assert len(data["prompts"]) == 1
    assert data["prompts"][0]["id"] == "p1"


def test_collection_from_dict():
    data = {
        "name": "Col 1",
        "description": "Desc",
        "version": "2.0",
        "prompts": [
            {"id": "p1", "title": "P1", "content": "C1", "category": "general",
             "tags": [], "variables": [], "description": "", "author": "",
             "created_at": "2023-01-01", "updated_at": "2023-01-01"}
        ]
    }
    collection = Collection.from_dict(data)
    assert collection.name == "Col 1"
    assert collection.version == "2.0"
    assert len(collection.prompts) == 1
    assert collection.prompts[0].id == "p1"
