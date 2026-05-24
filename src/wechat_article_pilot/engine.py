"""
Export engine - orchestrates the full article export pipeline.
"""

import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Dict, List, Optional

from rich.console import Console
from rich.progress import (
    BarColumn,
    MofNCompleteColumn,
    Progress,
    SpinnerColumn,
    TaskProgressColumn,
    TextColumn,
    TimeElapsedColumn,
)

from .config import is_exported, load_config, mark_exported
from .converter import ContentConverter
from .fetcher import ArticleFetcher
from .http_client import HttpClient

console = Console()


class ExportEngine:
    """Main export engine that orchestrates article fetching and saving."""

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or load_config()
        self.client = HttpClient(self.config)
        self.fetcher = ArticleFetcher(self.client)
        self.converter = ContentConverter(
            output_dir=self.config.get("output_dir", "./output"),
            save_images=self.config.get("save_images", True),
        )
        self.stats = {
            "total": 0,
            "success": 0,
            "skipped": 0,
            "failed": 0,
            "errors": [],
        }

    def export_by_account(
        self,
        account_name: str,
        max_articles: int = 0,
        fmt: str = "markdown",
        pages: int = 1,
    ) -> Dict:
        """
        Export articles from a WeChat official account.
        If max_articles > 0, limit the number of articles to export.
        """
        console.print(f"\n[bold cyan]🔍 Searching account:[/] [yellow]{account_name}[/]")

        # Search for the account
        account_info = self.fetcher.search_account(account_name)
        if account_info:
            console.print(
                f"[green]✓ Found:[/] {account_info['name']}"
                + (f" (ID: {account_info['wechat_id']})" if account_info["wechat_id"] else "")
            )
        else:
            console.print(f"[yellow]⚠ Account not found via search, will try direct article search...[/]")

        # Collect articles across pages
        all_articles = []
        for page in range(1, pages + 1):
            console.print(f"[dim]  Fetching page {page}...[/]")
            articles = self.fetcher.get_account_articles(account_name, page=page)
            if not articles:
                console.print(f"[dim]  No more articles on page {page}.[/]")
                break
            all_articles.extend(articles)
            if page < pages:
                time.sleep(1)  # Rate limiting

        if not all_articles:
            console.print(f"[red]✗ No articles found for account: {account_name}[/]")
            return self.stats

        # Apply limit
        if max_articles > 0:
            all_articles = all_articles[:max_articles]

        self.stats["total"] = len(all_articles)
        console.print(f"[bold]📋 Found {len(all_articles)} articles, starting export...[/]\n")

        # Export articles
        self._export_articles(all_articles, account_name, fmt)
        return self.stats

    def export_by_keyword(
        self,
        keyword: str,
        max_articles: int = 10,
        fmt: str = "markdown",
        pages: int = 1,
    ) -> Dict:
        """
        Export articles by keyword search.
        """
        console.print(f"\n[bold cyan]🔍 Searching articles by keyword:[/] [yellow]{keyword}[/]")

        all_articles = []
        for page in range(1, pages + 1):
            console.print(f"[dim]  Fetching page {page}...[/]")
            articles = self.fetcher.search_articles_by_keyword(keyword, page=page)
            if not articles:
                break
            all_articles.extend(articles)
            if page < pages:
                time.sleep(1)

        if not all_articles:
            console.print(f"[red]✗ No articles found for keyword: {keyword}[/]")
            return self.stats

        if max_articles > 0:
            all_articles = all_articles[:max_articles]

        self.stats["total"] = len(all_articles)
        console.print(f"[bold]📋 Found {len(all_articles)} articles, starting export...[/]\n")

        account_label = f"keyword_{keyword}"
        self._export_articles(all_articles, account_label, fmt)
        return self.stats

    def export_by_urls(
        self,
        urls: List[str],
        account_name: str = "manual_export",
        fmt: str = "markdown",
    ) -> Dict:
        """
        Export articles from a list of direct URLs.
        """
        articles = [{"title": f"Article_{i+1}", "url": url, "account": account_name} for i, url in enumerate(urls)]
        self.stats["total"] = len(articles)
        console.print(f"\n[bold cyan]📥 Exporting {len(articles)} articles from URLs...[/]\n")
        self._export_articles(articles, account_name, fmt)
        return self.stats

    def _export_articles(self, articles: List[Dict], account: str, fmt: str):
        """Export a list of articles with progress display."""
        concurrency = self.config.get("concurrency", 3)
        dedup = self.config.get("dedup_enabled", True)

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            MofNCompleteColumn(),
            TaskProgressColumn(),
            TimeElapsedColumn(),
            console=console,
        ) as progress:
            task = progress.add_task("[cyan]Exporting...", total=len(articles))

            with ThreadPoolExecutor(max_workers=concurrency) as executor:
                futures = {}
                for article in articles:
                    # Check dedup
                    if dedup and is_exported(account, article["url"]):
                        self.stats["skipped"] += 1
                        progress.advance(task)
                        continue

                    future = executor.submit(
                        self._export_single_article, article, account, fmt
                    )
                    futures[future] = article

                for future in as_completed(futures):
                    article = futures[future]
                    try:
                        result = future.result()
                        if result:
                            self.stats["success"] += 1
                            progress.update(
                                task,
                                description=f"[green]✓[/] {article.get('title', '')[:40]}",
                            )
                        else:
                            self.stats["failed"] += 1
                            self.stats["errors"].append(
                                f"Failed: {article.get('title', article.get('url', 'unknown'))}"
                            )
                            progress.update(
                                task,
                                description=f"[red]✗[/] {article.get('title', '')[:40]}",
                            )
                    except Exception as e:
                        self.stats["failed"] += 1
                        self.stats["errors"].append(f"Error: {article.get('url', '')} - {str(e)}")
                        progress.update(
                            task,
                            description=f"[red]✗[/] {article.get('title', '')[:40]}",
                        )

                    progress.advance(task)

    def _export_single_article(self, article_info: Dict, account: str, fmt: str) -> bool:
        """Fetch and save a single article. Returns True on success."""
        url = article_info.get("url", "")
        if not url:
            return False

        try:
            # Fetch full article content
            article = self.fetcher.fetch_article_content(url)
            if not article or not article.get("content_html"):
                return False

            # Merge metadata
            article["snippet"] = article_info.get("snippet", "")
            article["account"] = account

            # Save in specified format
            filepath = self.converter.save_article(article, account, fmt)
            if filepath:
                # Mark as exported
                mark_exported(account, url)
                return True

            return False
        except Exception:
            return False

    def print_summary(self):
        """Print export summary."""
        console.print("\n[bold]═══════════════════════════════════════[/]")
        console.print("[bold]          📊 Export Summary[/]")
        console.print("[bold]═══════════════════════════════════════[/]")
        console.print(f"  Total articles:  [cyan]{self.stats['total']}[/]")
        console.print(f"  ✅ Successful:    [green]{self.stats['success']}[/]")
        console.print(f"  ⏭️  Skipped:       [yellow]{self.stats['skipped']}[/]")
        console.print(f"  ❌ Failed:        [red]{self.stats['failed']}[/]")

        if self.stats["errors"]:
            console.print(f"\n[bold red]Errors:[/]")
            for err in self.stats["errors"][:10]:
                console.print(f"  [red]• {err}[/]")
            if len(self.stats["errors"]) > 10:
                console.print(f"  [dim]... and {len(self.stats['errors']) - 10} more[/]")

        output_dir = self.config.get("output_dir", "./output")
        console.print(f"\n[bold]📁 Output directory:[/] [cyan]{Path(output_dir).resolve()}[/]")
        console.print("[bold]═══════════════════════════════════════[/]\n")

    def close(self):
        """Close the HTTP client."""
        self.client.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()
