import sys
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from promptstash.models import PromptEntry
from promptstash.store import PromptStore

@pytest.fixture
def store(tmp_path):
    return PromptStore(base_dir=tmp_path)

@pytest.fixture
def sample_entry():
    return PromptEntry(id="test-1", title="Test 1", content="Content", category="cat1", tags=["t1"])

def test_store_init(tmp_path):
    store = PromptStore(base_dir=tmp_path)
    assert store.base_dir == tmp_path

def test_add_prompt(store, sample_entry):
    store.add(sample_entry)
    retrieved = store.get("test-1")
    assert retrieved is not None
    assert retrieved.id == "test-1"

def test_add_duplicate_raises(store, sample_entry):
    store.add(sample_entry)
    with pytest.raises(ValueError, match="already exists"):
        store.add(sample_entry)

def test_get_nonexistent(store):
    assert store.get("nonexistent") is None

def test_delete_prompt(store, sample_entry):
    store.add(sample_entry)
    assert store.delete("test-1") is True
    assert store.get("test-1") is None

def test_delete_nonexistent(store):
    assert store.delete("nonexistent") is False

def test_update_prompt(store, sample_entry):
    store.add(sample_entry)
    sample_entry.title = "Updated Title"
    store.update(sample_entry)
    updated = store.get("test-1")
    assert updated.title == "Updated Title"

def test_list_all(store, sample_entry):
    store.add(sample_entry)
    store.add(PromptEntry(id="test-2", title="Test 2", content="C"))
    all_prompts = store.list_all()
    assert len(all_prompts) == 2

def test_list_by_category(store, sample_entry):
    store.add(sample_entry)
    store.add(PromptEntry(id="test-2", title="Test 2", content="C", category="cat2"))
    cat1_prompts = store.list_by_category("cat1")
    assert len(cat1_prompts) == 1
    assert cat1_prompts[0].id == "test-1"

def test_list_by_tag(store, sample_entry):
    store.add(sample_entry)
    store.add(PromptEntry(id="test-2", title="Test 2", content="C", tags=["t2"]))
    t1_prompts = store.list_by_tag("t1")
    assert len(t1_prompts) == 1
    assert t1_prompts[0].id == "test-1"
