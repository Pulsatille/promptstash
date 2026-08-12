import sys
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from promptstash.template import PromptTemplate

def test_extract_variables():
    content = "Hello {{name}}, welcome to {{place}}"
    vars = PromptTemplate.extract_variables(content)
    assert len(vars) == 2
    assert vars[0]["name"] == "name"
    assert vars[1]["name"] == "place"

def test_extract_variables_with_defaults():
    content = "Hello {{name:World}}"
    vars = PromptTemplate.extract_variables(content)
    assert len(vars) == 1
    assert vars[0]["name"] == "name"
    assert vars[0]["default"] == "World"

def test_extract_no_variables():
    content = "Hello World"
    assert len(PromptTemplate.extract_variables(content)) == 0

def test_render_simple():
    content = "Hello {{name}}"
    result = PromptTemplate.render(content, {"name": "Alice"})
    assert result == "Hello Alice"

def test_render_with_defaults():
    content = "Hello {{name:World}}"
    result = PromptTemplate.render(content, {})
    assert result == "Hello World"

def test_render_missing_variable_uses_default():
    content = "Hello {{name:World}}"
    result = PromptTemplate.render(content, {})
    assert result == "Hello World"

def test_validate_variables_all_provided():
    content = "Hello {{name}}"
    missing = PromptTemplate.validate_variables(content, {"name": "Alice"})
    assert len(missing) == 0

def test_validate_variables_missing():
    content = "Hello {{name}} and {{other}}"
    missing = PromptTemplate.validate_variables(content, {"name": "Alice"})
    assert "other" in missing
