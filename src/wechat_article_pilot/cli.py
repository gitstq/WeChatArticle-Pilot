"""
CLI interface for WeChatArticle Pilot.
"""

import json
import sys
from pathlib import Path
from typing import List, Optional

import click
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from . import __version__
from .config import CONFIG_FILE, HISTORY_FILE, load_config, save_config
from .engine import ExportEngine

console = Console()


def print_banner():
    """Print the application banner."""
    banner = """
[bold cyan]
╔══════════════════════════════════════════════╗
║     🚀 WeChatArticle Pilot v{}          ║
║  Lightweight Terminal WeChat Article       ║
║  Batch Exporter                             ║
╚══════════════════════════════════════════════╝
[/]
    """.format(__version__)
    console.print(banner)


@click.group()
@click.version_option(version=__version__, prog_name="wechat-pilot")
def main():
    """🚀 WeChatArticle Pilot - Lightweight Terminal WeChat Official Account Article Batch Exporter"""
    pass


@main.command()
@click.argument("account")
@click.option("-n", "--max-articles", default=10, help="Maximum number of articles to export (0 = unlimited).")
@click.option("-f", "--format", "fmt", type=click.Choice(["markdown", "html", "json", "txt"]), default="markdown", help="Output format.")
@click.option("-p", "--pages", default=1, help="Number of search result pages to fetch.")
@click.option("-o", "--output", default="./output", help="Output directory.")
@click.option("-w", "--workers", default=3, help="Number of concurrent workers.")
@click.option("--no-images", is_flag=True, help="Skip downloading images.")
@click.option("--no-dedup", is_flag=True, help="Disable deduplication check.")
def account(account, max_articles, fmt, pages, output, workers, no_images, no_dedup):
    """Export articles from a WeChat official account."""
    print_banner()

    config = load_config()
    config["output_dir"] = output
    config["format"] = fmt
    config["concurrency"] = workers
    config["save_images"] = not no_images
    config["dedup_enabled"] = not no_dedup

    with ExportEngine(config) as engine:
        engine.export_by_account(
            account_name=account,
            max_articles=max_articles,
            fmt=fmt,
            pages=pages,
        )
        engine.print_summary()


@main.command()
@click.argument("keyword")
@click.option("-n", "--max-articles", default=10, help="Maximum number of articles to export.")
@click.option("-f", "--format", "fmt", type=click.Choice(["markdown", "html", "json", "txt"]), default="markdown", help="Output format.")
@click.option("-p", "--pages", default=1, help="Number of search result pages to fetch.")
@click.option("-o", "--output", default="./output", help="Output directory.")
@click.option("-w", "--workers", default=3, help="Number of concurrent workers.")
@click.option("--no-images", is_flag=True, help="Skip downloading images.")
@click.option("--no-dedup", is_flag=True, help="Disable deduplication check.")
def search(keyword, max_articles, fmt, pages, output, workers, no_images, no_dedup):
    """Search and export articles by keyword."""
    print_banner()

    config = load_config()
    config["output_dir"] = output
    config["format"] = fmt
    config["concurrency"] = workers
    config["save_images"] = not no_images
    config["dedup_enabled"] = not no_dedup

    with ExportEngine(config) as engine:
        engine.export_by_keyword(
            keyword=keyword,
            max_articles=max_articles,
            fmt=fmt,
            pages=pages,
        )
        engine.print_summary()


@main.command()
@click.argument("urls", nargs=-1, required=True)
@click.option("-a", "--account", default="manual_export", help="Account label for organizing output.")
@click.option("-f", "--format", "fmt", type=click.Choice(["markdown", "html", "json", "txt"]), default="markdown", help="Output format.")
@click.option("-o", "--output", default="./output", help="Output directory.")
@click.option("--no-images", is_flag=True, help="Skip downloading images.")
def url(urls, account, fmt, output, no_images):
    """Export articles from direct URLs."""
    print_banner()

    config = load_config()
    config["output_dir"] = output
    config["format"] = fmt
    config["save_images"] = not no_images

    with ExportEngine(config) as engine:
        engine.export_by_urls(
            urls=list(urls),
            account_name=account,
            fmt=fmt,
        )
        engine.print_summary()


@main.command()
@click.option("--cookie", prompt=True, hide_input=True, help="Set WeChat cookie for authentication.")
def config(cookie):
    """Configure WeChatArticle Pilot settings."""
    print_banner()

    current = load_config()
    console.print("[bold cyan]⚙️  Configuration[/]\n")

    # Update cookie
    if cookie:
        current["cookie"] = cookie

    # Interactive prompts for other settings
    output_dir = click.prompt("Output directory", default=current.get("output_dir", "./output"))
    current["output_dir"] = output_dir

    fmt = click.prompt(
        "Default format",
        type=click.Choice(["markdown", "html", "json", "txt"]),
        default=current.get("format", "markdown"),
    )
    current["format"] = fmt

    workers = click.prompt("Concurrent workers", default=current.get("concurrency", 3), type=int)
    current["concurrency"] = workers

    save_images = click.confirm("Save images locally", default=current.get("save_images", True))
    current["save_images"] = save_images

    dedup = click.confirm("Enable deduplication", default=current.get("dedup_enabled", True))
    current["dedup_enabled"] = dedup

    save_config(current)

    console.print(f"\n[green]✅ Configuration saved to:[/] [cyan]{CONFIG_FILE}[/]")
    console.print(f"[dim]History file:[/] [dim]{HISTORY_FILE}[/]")


@main.command()
def history():
    """Show export history."""
    print_banner()

    from .config import load_history

    history_data = load_history()

    if not history_data:
        console.print("[yellow]No export history found.[/]")
        return

    table = Table(title="📋 Export History")
    table.add_column("Account", style="cyan")
    table.add_column("Articles Exported", style="green", justify="right")

    total = 0
    for account, urls in sorted(history_data.items()):
        count = len(urls)
        total += count
        table.add_row(account, str(count))

    table.add_row("[bold]Total[/]", f"[bold]{total}[/]")
    console.print(table)


@main.command()
def clear_history():
    """Clear all export history."""
    print_banner()

    from .config import HISTORY_FILE, save_history

    if click.confirm("Are you sure you want to clear all export history?"):
        save_history({})
        console.print("[green]✅ Export history cleared.[/]")
    else:
        console.print("[yellow]Cancelled.[/]")


if __name__ == "__main__":
    main()
