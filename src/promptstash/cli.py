"""
PromptStash CLI — Beautiful command-line interface for managing AI prompts.
"""

import os
import click
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.syntax import Syntax
from rich.text import Text

from .store import PromptStore
from .search import PromptSearch
from .template import PromptTemplate
from .models import PromptEntry

# Use ASCII-safe symbols for cross-platform compatibility
OK = "[green]+[/green]"
ERR = "[red]x[/red]"
WARN = "[yellow]![/yellow]"

console = Console()


def _get_store() -> PromptStore:
    """Get or create the default PromptStore."""
    return PromptStore()


@click.group()
@click.version_option(package_name="promptstash")
def cli():
    """PromptStash - Your Personal AI Prompt Library.

    Organize, search, and reuse prompts across AI coding agents.
    """
    pass


@cli.command()
def init():
    """Initialize the PromptStash directory."""
    store = _get_store()
    console.print(
        Panel(
            f"[green]+[/green] PromptStash initialized at [bold]{store.base_dir}[/bold]",
            title="[bold blue]PromptStash[/bold blue]",
            border_style="blue",
        )
    )


@cli.command()
@click.option("--title", "-t", required=True, help="Prompt title")
@click.option("--content", "-c", required=True, help="Prompt content (use {{var}} for template variables)")
@click.option("--category", "-g", default="general", help="Category (default: general)")
@click.option("--tags", "-T", default="", help="Comma-separated tags")
@click.option("--description", "-d", default="", help="Short description")
@click.option("--author", "-a", default="", help="Author name")
def add(title: str, content: str, category: str, tags: str, description: str, author: str):
    """Add a new prompt to your library."""
    store = _get_store()
    tag_list = [t.strip() for t in tags.split(",") if t.strip()] if tags else []

    # Auto-detect variables from content
    variables = PromptTemplate.extract_variables(content)

    entry = PromptEntry(
        id="",  # Will be auto-generated from title
        title=title,
        content=content,
        category=category,
        tags=tag_list,
        variables=variables,
        description=description,
        author=author,
    )

    try:
        store.add(entry)
        console.print(f"[green]+[/green] Added prompt: [bold]{entry.id}[/bold] ({title})")
    except ValueError as e:
        console.print(f"[red]x[/red] Error: {e}")


@cli.command()
@click.argument("id")
def get(id: str):
    """Display a prompt by ID."""
    store = _get_store()
    entry = store.get(id)

    if entry is None:
        console.print(f"[red]x[/red] Prompt '{id}' not found.")
        return

    # Build display panel
    meta = Text()
    meta.append(f"Category: ", style="dim")
    meta.append(f"{entry.category}\n", style="cyan")
    meta.append(f"Tags: ", style="dim")
    meta.append(f"{', '.join(entry.tags) if entry.tags else 'none'}\n", style="yellow")
    if entry.description:
        meta.append(f"Description: ", style="dim")
        meta.append(f"{entry.description}\n", style="")
    if entry.variables:
        meta.append(f"Variables: ", style="dim")
        var_names = [v["name"] for v in entry.variables]
        meta.append(f"{', '.join(var_names)}\n", style="magenta")
    meta.append(f"Updated: ", style="dim")
    meta.append(f"{entry.updated_at}", style="dim italic")

    console.print(Panel(meta, title=f"[bold]{entry.title}[/bold]", border_style="blue"))
    console.print(
        Syntax(entry.content, "markdown", theme="monokai", line_numbers=False, word_wrap=True)
    )


@cli.command()
@click.argument("query")
@click.option("--category", "-g", default=None, help="Filter by category")
@click.option("--tag", "-T", default=None, help="Filter by tag")
@click.option("--limit", "-n", default=10, help="Max results (default: 10)")
def search(query: str, category: str, tag: str, limit: int):
    """Search prompts by keyword."""
    store = _get_store()
    searcher = PromptSearch(store)
    tags_filter = [tag] if tag else None
    results = searcher.search(query, category=category, tags=tags_filter, limit=limit)

    if not results:
        console.print(f"[yellow]No results found for '{query}'[/yellow]")
        return

    table = Table(title=f"Search Results: '{query}'", border_style="blue")
    table.add_column("ID", style="cyan", no_wrap=True)
    table.add_column("Title", style="bold")
    table.add_column("Category", style="green")
    table.add_column("Tags", style="yellow")
    table.add_column("Score", style="magenta", justify="right")

    for entry, score in results:
        table.add_row(
            entry.id,
            entry.title,
            entry.category,
            ", ".join(entry.tags[:3]),
            f"{score:.1f}",
        )

    console.print(table)


@cli.command("list")
@click.option("--category", "-g", default=None, help="Filter by category")
@click.option("--tag", "-T", default=None, help="Filter by tag")
def list_prompts(category: str, tag: str):
    """List all prompts in your library."""
    store = _get_store()

    if category:
        prompts = store.list_by_category(category)
    elif tag:
        prompts = store.list_by_tag(tag)
    else:
        prompts = store.list_all()

    if not prompts:
        console.print("[yellow]No prompts found.[/yellow]")
        return

    table = Table(title="Prompt Library", border_style="blue")
    table.add_column("ID", style="cyan", no_wrap=True)
    table.add_column("Title", style="bold")
    table.add_column("Category", style="green")
    table.add_column("Tags", style="yellow")
    table.add_column("Vars", style="magenta", justify="center")

    for entry in prompts:
        var_count = str(len(entry.variables)) if entry.variables else "0"
        table.add_row(
            entry.id,
            entry.title,
            entry.category,
            ", ".join(entry.tags[:3]),
            var_count,
        )

    console.print(table)
    console.print(f"\n[dim]Total: {len(prompts)} prompts[/dim]")


@cli.command()
@click.argument("id")
@click.option("--var", "-v", multiple=True, help="Variable in key=value format")
def use(id: str, var: tuple):
    """Render a prompt with template variables."""
    store = _get_store()
    entry = store.get(id)

    if entry is None:
        console.print(f"[red]x[/red] Prompt '{id}' not found.")
        return

    # Parse variables from --var flags
    variables = {}
    for v in var:
        if "=" in v:
            key, value = v.split("=", 1)
            variables[key.strip()] = value.strip()

    # Check for missing variables
    missing = PromptTemplate.validate_variables(entry.content, variables)
    if missing:
        console.print(f"[yellow]Missing variables: {', '.join(missing)}[/yellow]")
        # Prompt interactively for missing variables
        for name in missing:
            value = click.prompt(f"  Enter value for '{name}'")
            variables[name] = value

    rendered = PromptTemplate.render(entry.content, variables, store=store)

    console.print(Panel(
        rendered,
        title=f"[bold]{entry.title}[/bold] (rendered)",
        border_style="green",
    ))


@cli.command("import")
@click.argument("filepath", type=click.Path(exists=True))
def import_prompts(filepath: str):
    """Import prompts from a YAML or JSON file."""
    from .io.importer import PromptImporter

    store = _get_store()

    try:
        if filepath.endswith(".yaml") or filepath.endswith(".yml"):
            entries = PromptImporter.from_yaml(filepath)
        elif filepath.endswith(".json"):
            entries = PromptImporter.from_json(filepath)
        elif filepath.endswith(".md"):
            entries = [PromptImporter.from_markdown(filepath)]
        else:
            console.print("[red]x[/red] Unsupported file format. Use .yaml, .json, or .md")
            return

        count = 0
        for entry in entries:
            try:
                store.add(entry)
                count += 1
            except ValueError:
                store.add(entry, overwrite=True)
                count += 1

        console.print(f"[green]+[/green] Imported {count} prompt(s) from {filepath}")
    except Exception as e:
        console.print(f"[red]x[/red] Import error: {e}")


@cli.command()
@click.option("--format", "-f", "fmt", type=click.Choice(["yaml", "json", "md"]), default="yaml")
@click.option("--output", "-o", default=None, help="Output file path (default: stdout)")
def export(fmt: str, output: str):
    """Export all prompts to a file."""
    from .io.exporter import PromptExporter

    store = _get_store()
    prompts = store.list_all()

    if not prompts:
        console.print("[yellow]No prompts to export.[/yellow]")
        return

    if fmt == "yaml":
        result = PromptExporter.to_yaml(prompts, output)
    elif fmt == "json":
        result = PromptExporter.to_json(prompts, output)
    elif fmt == "md":
        result = PromptExporter.to_markdown(prompts[0], output)  # Only first for single md
    else:
        result = ""

    if output:
        console.print(f"[green]+[/green] Exported {len(prompts)} prompts to {output}")
    else:
        console.print(result)


@cli.command()
@click.argument("id")
@click.confirmation_option(prompt="Are you sure you want to delete this prompt?")
def delete(id: str):
    """Delete a prompt by ID."""
    store = _get_store()

    if store.delete(id):
        console.print(f"[green]+[/green] Deleted prompt: [bold]{id}[/bold]")
    else:
        console.print(f"[red]x[/red] Prompt '{id}' not found.")


@cli.command()
def categories():
    """List all categories with prompt counts."""
    store = _get_store()
    prompts = store.list_all()

    if not prompts:
        console.print("[yellow]No prompts found.[/yellow]")
        return

    cat_counts: dict[str, int] = {}
    for p in prompts:
        cat_counts[p.category] = cat_counts.get(p.category, 0) + 1

    table = Table(title="Categories", border_style="blue")
    table.add_column("Category", style="green bold")
    table.add_column("Count", style="cyan", justify="right")

    for cat, count in sorted(cat_counts.items()):
        table.add_row(cat, str(count))

    console.print(table)


@cli.command()
def tags():
    """List all tags with counts."""
    store = _get_store()
    prompts = store.list_all()

    if not prompts:
        console.print("[yellow]No prompts found.[/yellow]")
        return

    tag_counts: dict[str, int] = {}
    for p in prompts:
        for t in p.tags:
            tag_counts[t] = tag_counts.get(t, 0) + 1

    table = Table(title="Tags", border_style="blue")
    table.add_column("Tag", style="yellow bold")
    table.add_column("Count", style="cyan", justify="right")

    for tag, count in sorted(tag_counts.items(), key=lambda x: -x[1]):
        table.add_row(tag, str(count))

    console.print(table)


if __name__ == "__main__":
    cli()
