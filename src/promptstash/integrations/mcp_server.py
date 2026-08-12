"""
PromptStash MCP Server — Expose prompts as tools for AI coding agents.

This module implements a Model Context Protocol (MCP) server that allows
AI agents (Codex, Claude Code, Cursor, etc.) to search, retrieve, and
render prompts from your PromptStash library.

Install the MCP dependency:
    pip install promptstash[mcp]

Run the server:
    python -m promptstash.integrations.mcp_server
"""

from __future__ import annotations

import json
import sys
from typing import Any

try:
    from mcp.server import Server
    from mcp.server.stdio import stdio_server
    from mcp.types import Tool, TextContent

    MCP_AVAILABLE = True
except ImportError:
    MCP_AVAILABLE = False


from ..store import PromptStore
from ..search import PromptSearch
from ..template import PromptTemplate


def create_mcp_server(store: PromptStore | None = None) -> Any:
    """Create and configure an MCP server instance.

    Args:
        store: Optional PromptStore instance. If None, uses the default store.

    Returns:
        Configured MCP Server instance.

    Raises:
        ImportError: If the mcp package is not installed.
    """
    if not MCP_AVAILABLE:
        raise ImportError(
            "MCP package is required for server mode. "
            "Install with: pip install promptstash[mcp]"
        )

    if store is None:
        store = PromptStore()

    searcher = PromptSearch(store)
    server = Server("promptstash")

    @server.list_tools()
    async def list_tools() -> list[Tool]:
        """List available PromptStash tools."""
        return [
            Tool(
                name="search_prompts",
                description="Search your prompt library by keyword",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "query": {"type": "string", "description": "Search query"},
                        "category": {"type": "string", "description": "Filter by category (optional)"},
                        "limit": {"type": "integer", "description": "Max results (default: 10)"},
                    },
                    "required": ["query"],
                },
            ),
            Tool(
                name="get_prompt",
                description="Get a specific prompt by ID",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "id": {"type": "string", "description": "Prompt ID"},
                    },
                    "required": ["id"],
                },
            ),
            Tool(
                name="render_prompt",
                description="Render a prompt template with variables",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "id": {"type": "string", "description": "Prompt ID"},
                        "variables": {
                            "type": "object",
                            "description": "Key-value pairs for template variables",
                        },
                    },
                    "required": ["id"],
                },
            ),
            Tool(
                name="list_categories",
                description="List all prompt categories",
                inputSchema={"type": "object", "properties": {}},
            ),
            Tool(
                name="add_prompt",
                description="Add a new prompt to the library",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "title": {"type": "string", "description": "Prompt title"},
                        "content": {"type": "string", "description": "Prompt content"},
                        "category": {"type": "string", "description": "Category (default: general)"},
                        "tags": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "Tags for the prompt",
                        },
                    },
                    "required": ["title", "content"],
                },
            ),
        ]

    @server.call_tool()
    async def call_tool(name: str, arguments: dict) -> list[TextContent]:
        """Handle tool calls from AI agents."""
        try:
            if name == "search_prompts":
                query = arguments["query"]
                category = arguments.get("category")
                limit = arguments.get("limit", 10)
                results = searcher.search(query, category=category, limit=limit)
                output = [
                    {
                        "id": entry.id,
                        "title": entry.title,
                        "category": entry.category,
                        "tags": entry.tags,
                        "score": round(score, 2),
                        "preview": entry.content[:200],
                    }
                    for entry, score in results
                ]
                return [TextContent(type="text", text=json.dumps(output, indent=2))]

            elif name == "get_prompt":
                entry = store.get(arguments["id"])
                if entry is None:
                    return [TextContent(type="text", text=f"Prompt '{arguments['id']}' not found.")]
                return [TextContent(type="text", text=json.dumps(entry.to_dict(), indent=2))]

            elif name == "render_prompt":
                entry = store.get(arguments["id"])
                if entry is None:
                    return [TextContent(type="text", text=f"Prompt '{arguments['id']}' not found.")]
                variables = arguments.get("variables", {})
                rendered = PromptTemplate.render(entry.content, variables, store=store)
                return [TextContent(type="text", text=rendered)]

            elif name == "list_categories":
                prompts = store.list_all()
                cats: dict[str, int] = {}
                for p in prompts:
                    cats[p.category] = cats.get(p.category, 0) + 1
                return [TextContent(type="text", text=json.dumps(cats, indent=2))]

            elif name == "add_prompt":
                from ..models import PromptEntry as PE

                entry = PE(
                    id="",
                    title=arguments["title"],
                    content=arguments["content"],
                    category=arguments.get("category", "general"),
                    tags=arguments.get("tags", []),
                    variables=PromptTemplate.extract_variables(arguments["content"]),
                )
                store.add(entry)
                return [TextContent(type="text", text=f"Added prompt: {entry.id}")]

            else:
                return [TextContent(type="text", text=f"Unknown tool: {name}")]

        except Exception as e:
            return [TextContent(type="text", text=f"Error: {str(e)}")]

    return server


async def _run_server():
    """Run the MCP server using stdio transport."""
    server = create_mcp_server()
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream)


def main():
    """Entry point for MCP server."""
    if not MCP_AVAILABLE:
        print("Error: MCP package not installed.", file=sys.stderr)
        print("Install with: pip install promptstash[mcp]", file=sys.stderr)
        sys.exit(1)

    import asyncio

    asyncio.run(_run_server())


if __name__ == "__main__":
    main()
