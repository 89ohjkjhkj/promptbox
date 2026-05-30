"""CLI interface for PromptBox using Click + Rich."""

import click
import pyperclip
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from rich.syntax import Syntax
from rich import print as rprint
from . import storage

console = Console()


def _extract_variables(content: str):
    """Extract {{variable}} placeholders from content."""
    import re
    return list(set(re.findall(r"\{\{(\w+)\}\}", content)))


@click.group()
@click.version_option("0.1.0", prog_name="promptbox")
def cli():
    """💧 PromptBox - Your local AI prompt manager.

    Store, organize, search, and reuse your best AI prompts.
    """
    pass


@cli.command("add")
@click.option("--title", "-t", prompt="Prompt title", help="Title for the prompt")
@click.option("--tags", "-g", default="", help="Comma-separated tags (e.g. writing,coding)")
@click.option("--desc", "-d", default="", help="Short description")
def add(title, tags, desc):
    """Add a new prompt."""
    console.print("[bold cyan]Enter your prompt content[/bold cyan] (press Enter twice to finish):\n")
    lines = []
    empty_count = 0
    while True:
        try:
            line = input()
            if line == "":
                empty_count += 1
                if empty_count >= 2:
                    break
                lines.append(line)
            else:
                empty_count = 0
                lines.append(line)
        except EOFError:
            break

    content = "\n".join(lines).rstrip()
    if not content:
        console.print("[red]Error: Prompt content cannot be empty.[/red]")
        return

    tag_list = [t.strip() for t in tags.split(",") if t.strip()] if tags else []
    prompt = storage.add_prompt(title, content, tag_list, desc)
    console.print(f"\n[green]✓ Saved![/green] ID: [bold]{prompt['id']}[/bold]  Title: [bold]{title}[/bold]")


@cli.command("list")
@click.option("--tag", "-g", default="", help="Filter by tag")
@click.option("--limit", "-n", default=20, help="Max results to show")
def list_prompts(tag, limit):
    """List all saved prompts."""
    prompts = storage.load_all()
    if tag:
        prompts = [p for p in prompts if tag.lower() in [t.lower() for t in p.get("tags", [])]]

    if not prompts:
        console.print("[yellow]No prompts found.[/yellow] Use [bold]pb add[/bold] to create one.")
        return

    prompts = prompts[:limit]
    table = Table(title=f"💧 PromptBox ({len(prompts)} prompts)", border_style="cyan")
    table.add_column("ID", style="bold yellow", width=10)
    table.add_column("Title", style="bold white", width=30)
    table.add_column("Tags", style="cyan", width=20)
    table.add_column("Used", justify="right", width=6)
    table.add_column("Updated", width=12)

    for p in prompts:
        tags_str = ", ".join(p.get("tags", [])) or "-"
        updated = p.get("updated_at", "")[:10]
        table.add_row(p["id"], p["title"], tags_str, str(p.get("use_count", 0)), updated)

    console.print(table)


@cli.command("use")
@click.argument("prompt_id")
@click.option("--copy/--no-copy", default=True, help="Copy to clipboard (default: yes)")
def use(prompt_id, copy):
    """Use a prompt — fill variables and copy to clipboard."""
    p = storage.get_prompt(prompt_id)
    if not p:
        console.print(f"[red]Prompt '{prompt_id}' not found.[/red]")
        return

    content = p["content"]
    variables = _extract_variables(content)

    filled = {}
    if variables:
        console.print(f"\n[bold cyan]This prompt has {len(variables)} variable(s):[/bold cyan]")
        for var in variables:
            val = Prompt.ask(f"  [yellow]{{{{ {var} }}}}[/yellow]")
            filled[var] = val
        content = storage.fill_variables(content, filled)

    console.print(Panel(content, title=f"[bold]{p['title']}[/bold]", border_style="green"))

    if copy:
        try:
            pyperclip.copy(content)
            console.print("[green]✓ Copied to clipboard![/green]")
        except Exception:
            console.print("[yellow]⚠ Could not copy to clipboard (pyperclip issue).[/yellow]")

    storage.increment_use(prompt_id)


@cli.command("search")
@click.argument("query")
def search(query):
    """Search prompts by title, content, or tags."""
    results = storage.search_prompts(query)
    if not results:
        console.print(f"[yellow]No results for '[bold]{query}[/bold]'.[/yellow]")
        return

    console.print(f"\n[bold cyan]Found {len(results)} result(s) for '{query}':[/bold cyan]\n")
    for p in results:
        tags_str = ", ".join(p.get("tags", [])) or "no tags"
        preview = p["content"][:80].replace("\n", " ") + ("..." if len(p["content"]) > 80 else "")
        rprint(f"  [bold yellow]{p['id']}[/bold yellow]  [bold]{p['title']}[/bold]  [cyan]({tags_str})[/cyan]")
        rprint(f"       [dim]{preview}[/dim]\n")


@cli.command("show")
@click.argument("prompt_id")
def show(prompt_id):
    """Show full content of a prompt."""
    p = storage.get_prompt(prompt_id)
    if not p:
        console.print(f"[red]Prompt '{prompt_id}' not found.[/red]")
        return

    console.print(Panel(
        p["content"],
        title=f"[bold]{p['title']}[/bold]  [dim]({p['id']})[/dim]",
        subtitle=f"[cyan]Tags: {', '.join(p['tags']) or 'none'}[/cyan]  Used: {p['use_count']}x",
        border_style="cyan"
    ))


@cli.command("delete")
@click.argument("prompt_id")
def delete(prompt_id):
    """Delete a prompt."""
    p = storage.get_prompt(prompt_id)
    if not p:
        console.print(f"[red]Prompt '{prompt_id}' not found.[/red]")
        return

    if Confirm.ask(f"Delete '[bold]{p['title']}[/bold]'?"):
        storage.delete_prompt(prompt_id)
        console.print("[green]✓ Deleted.[/green]")
    else:
        console.print("[dim]Cancelled.[/dim]")


@cli.command("export")
@click.argument("path", default="promptbox_export.json")
def export(path):
    """Export all prompts to a JSON file."""
    storage.export_prompts(path)
    count = len(storage.load_all())
    console.print(f"[green]✓ Exported {count} prompts to[/green] [bold]{path}[/bold]")


@cli.command("import")
@click.argument("path")
def import_cmd(path):
    """Import prompts from a JSON file."""
    try:
        count = storage.import_prompts(path)
        console.print(f"[green]✓ Imported {count} new prompts from[/green] [bold]{path}[/bold]")
    except FileNotFoundError:
        console.print(f"[red]File not found: {path}[/red]")
    except Exception as e:
        console.print(f"[red]Import failed: {e}[/red]")


def main():
    cli()
