import sys
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from promptstash.models import PromptEntry
from promptstash.store import PromptStore
from promptstash.search import PromptSearch

@pytest.fixture
def store(tmp_path):
    store = PromptStore(base_dir=tmp_path)
    store.add(PromptEntry(id="p1", title="Python Basics", content="Learn Python", category="dev", tags=["python", "coding"]))
    store.add(PromptEntry(id="p2", title="Java Basics", content="Learn Java", category="dev", tags=["java", "coding"]))
    store.add(PromptEntry(id="p3", title="Recipe", content="Bake a cake", category="food", tags=["baking"]))
    return store

@pytest.fixture
def search_engine(store):
    return PromptSearch(store)

def test_search_by_title(search_engine):
    results = search_engine.search("Python")
    assert len(results) > 0
    assert results[0][0].id == "p1"

def test_search_by_tag(search_engine):
    results = search_engine.search("java")
    assert len(results) > 0
    assert results[0][0].id == "p2"

def test_search_by_content(search_engine):
    results = search_engine.search("cake")
    assert len(results) > 0
    assert results[0][0].id == "p3"

def test_search_fuzzy_match(search_engine):
    # Depending on implementation, 'pyton' should find 'Python'
    results = search_engine.search("pyton")
    assert len(results) > 0
    assert results[0][0].id == "p1"

def test_search_filter_by_category(search_engine):
    results = search_engine.search("Python", category="dev")
    assert len(results) >= 1
    results_food = search_engine.search("Python", category="food")
    assert len(results_food) == 0

def test_search_filter_by_tags(search_engine):
    results = search_engine.search("Basics", tags=["python"])
    assert len(results) == 1
    assert results[0][0].id == "p1"

def test_search_limit(search_engine):
    results = search_engine.search("Basics", limit=1)
    assert len(results) == 1

def test_search_no_results(search_engine):
    results = search_engine.search("xyz123")
    assert len(results) == 0
