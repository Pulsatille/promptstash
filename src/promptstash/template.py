import re
from typing import List, Dict, Any, Optional
from promptstash.store import PromptStore

class PromptTemplate:
    """Handles rendering and variables extraction for prompt templates."""

    VARIABLE_PATTERN = re.compile(r'\{\{\s*([a-zA-Z_][a-zA-Z0-9_]*)(?::([^}]*))?\s*\}\}')
    INCLUDE_PATTERN = re.compile(r'\{\{\s*>\s*([a-z0-9_-]+)\s*\}\}')

    @staticmethod
    def extract_variables(content: str) -> List[Dict[str, str]]:
        """Extract variables from content, returning a list of dicts with name and optional default."""
        variables = []
        for match in PromptTemplate.VARIABLE_PATTERN.finditer(content):
            var_name = match.group(1)
            default_val = match.group(2)
            if default_val is not None:
                default_val = default_val.strip()
            variables.append({'name': var_name, 'default': default_val})
        return variables

    @staticmethod
    def render(content: str, variables: Dict[str, Any], store: Optional[PromptStore] = None) -> str:
        """Render the prompt content by substituting variables and included templates."""
        rendered = content

        # Process includes
        if store:
            def replace_include(match):
                include_id = match.group(1)
                included_entry = store.get(include_id)
                if included_entry:
                    return included_entry.content
                return match.group(0)

            rendered = PromptTemplate.INCLUDE_PATTERN.sub(replace_include, rendered)

        # Process variables
        def replace_var(match):
            var_name = match.group(1)
            default_val = match.group(2)
            if default_val is not None:
                default_val = default_val.strip()

            if var_name in variables:
                return str(variables[var_name])
            elif default_val is not None:
                return default_val
            return match.group(0)

        rendered = PromptTemplate.VARIABLE_PATTERN.sub(replace_var, rendered)
        return rendered

    @staticmethod
    def validate_variables(content: str, provided: Dict[str, Any]) -> List[str]:
        """Validate that all required variables are provided."""
        missing = []
        extracted = PromptTemplate.extract_variables(content)
        for var in extracted:
            name = var['name']
            if name not in provided and var['default'] is None:
                if name not in missing:
                    missing.append(name)
        return missing
