"""
Article content converter - converts HTML to various output formats.
"""

import hashlib
import os
import re
from pathlib import Path
from typing import Dict, List, Optional
from urllib.parse import urljoin

from bs4 import BeautifulSoup


class ContentConverter:
    """Convert WeChat article HTML content to various formats."""

    def __init__(self, output_dir: str = "./output", save_images: bool = True):
        self.output_dir = Path(output_dir)
        self.save_images = save_images

    def _sanitize_filename(self, filename: str, max_length: int = 80) -> str:
        """Sanitize a string for use as a filename."""
        # Remove invalid characters
        filename = re.sub(r'[\\/*?:"<>|]', "", filename)
        # Replace whitespace with underscores
        filename = re.sub(r"\s+", "_", filename.strip())
        # Truncate
        if len(filename) > max_length:
            filename = filename[:max_length]
        return filename or "untitled"

    def _ensure_dir(self, account: str) -> Path:
        """Ensure output directory exists for an account."""
        dir_path = self.output_dir / self._sanitize_filename(account)
        dir_path.mkdir(parents=True, exist_ok=True)
        return dir_path

    def to_markdown(self, article: Dict, account: str) -> Optional[str]:
        """Convert article to Markdown format."""
        if not article.get("content_html"):
            return None

        soup = BeautifulSoup(article["content_html"], "lxml")

        # Process images
        if self.save_images:
            img_dir = self._ensure_dir(account) / "images"
            img_dir.mkdir(parents=True, exist_ok=True)

        lines = []
        lines.append(f"# {article.get('title', 'Untitled')}\n")
        lines.append(f"**Author**: {article.get('author', 'Unknown')}\n")
        if article.get("date"):
            lines.append(f"**Date**: {article['date']}\n")
        lines.append(f"**URL**: {article.get('url', '')}\n")
        lines.append("---\n")

        # Convert HTML to Markdown
        self._html_to_markdown(soup, lines, account)

        content = "\n".join(lines)
        return content

    def _html_to_markdown(self, soup: BeautifulSoup, lines: List[str], account: str):
        """Recursively convert HTML elements to Markdown lines."""
        for element in soup.children:
            if isinstance(element, str):
                text = element.strip()
                if text:
                    lines.append(text)
                continue

            tag = element.name
            if tag is None:
                continue

            if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
                level = int(tag[1])
                text = self._extract_inline_markdown(element)
                if text.strip():
                    lines.append(f"\n{'#' * level} {text.strip()}\n")

            elif tag == "p":
                text = self._extract_inline_markdown(element)
                if text.strip():
                    lines.append(f"\n{text.strip()}\n")

            elif tag in ("strong", "b"):
                text = element.get_text(strip=True)
                if text:
                    lines.append(f"**{text}**")

            elif tag in ("em", "i"):
                text = element.get_text(strip=True)
                if text:
                    lines.append(f"*{text}*")

            elif tag == "br":
                lines.append("")

            elif tag == "img":
                src = element.get("data-src") or element.get("src", "")
                alt = element.get("alt", "")
                if src:
                    if self.save_images:
                        local_path = self._download_image(src, account)
                        if local_path:
                            lines.append(f"\n![{alt}]({local_path})\n")
                        else:
                            lines.append(f"\n![{alt}]({src})\n")
                    else:
                        lines.append(f"\n![{alt}]({src})\n")

            elif tag == "a":
                href = element.get("href", "")
                text = element.get_text(strip=True)
                if text and href:
                    lines.append(f"[{text}]({href})")

            elif tag == "blockquote":
                text = element.get_text(strip=True)
                if text:
                    for line in text.split("\n"):
                        lines.append(f"> {line}")

            elif tag in ("ul", "ol"):
                for i, li in enumerate(element.find_all("li", recursive=False)):
                    text = self._extract_inline_markdown(li)
                    if text.strip():
                        prefix = f"{i + 1}. " if tag == "ol" else "- "
                        lines.append(f"{prefix}{text.strip()}")

            elif tag == "pre":
                code_tag = element.find("code")
                if code_tag:
                    code_text = code_tag.get_text()
                else:
                    code_text = element.get_text()
                lines.append(f"\n```\n{code_text}\n```\n")

            elif tag == "hr":
                lines.append("\n---\n")

            elif tag == "figure":
                # Handle figure with caption
                img = element.find("img")
                caption = element.find("figcaption")
                if img:
                    src = img.get("data-src") or img.get("src", "")
                    alt = img.get("alt", "")
                    cap_text = caption.get_text(strip=True) if caption else ""
                    if src:
                        if self.save_images:
                            local_path = self._download_image(src, account)
                            img_ref = local_path if local_path else src
                        else:
                            img_ref = src
                        lines.append(f"\n![{alt}]({img_ref})\n")
                        if cap_text:
                            lines.append(f"*{cap_text}*\n")

            else:
                # Recursively process children
                self._html_to_markdown(element, lines, account)

    def _extract_inline_markdown(self, element) -> str:
        """Extract text from an element, converting inline tags to Markdown."""
        parts = []
        for child in element.children:
            if isinstance(child, str):
                parts.append(child)
                continue
            if child.name in ("strong", "b"):
                text = child.get_text()
                if text.strip():
                    parts.append(f"**{text.strip()}**")
            elif child.name in ("em", "i"):
                text = child.get_text()
                if text.strip():
                    parts.append(f"*{text.strip()}*")
            elif child.name == "a":
                href = child.get("href", "")
                text = child.get_text()
                if text.strip() and href:
                    parts.append(f"[{text.strip()}]({href})")
                else:
                    parts.append(text)
            elif child.name == "br":
                parts.append("\n")
            elif child.name == "img":
                src = child.get("data-src") or child.get("src", "")
                alt = child.get("alt", "")
                if src:
                    parts.append(f"![{alt}]({src})")
            elif child.name in ("span", "font"):
                parts.append(child.get_text())
            else:
                parts.append(child.get_text())
        return "".join(parts)

    def _download_image(self, url: str, account: str) -> Optional[str]:
        """Download an image and return the local path. Returns None on failure."""
        try:
            import requests
            resp = requests.get(url, timeout=15, stream=True)
            resp.raise_for_status()

            # Determine extension from content-type
            content_type = resp.headers.get("Content-Type", "")
            ext = ".jpg"
            if "png" in content_type:
                ext = ".png"
            elif "gif" in content_type:
                ext = ".gif"
            elif "webp" in content_type:
                ext = ".webp"

            # Generate filename from URL hash
            url_hash = hashlib.md5(url.encode()).hexdigest()[:12]
            filename = f"img_{url_hash}{ext}"

            img_dir = self._ensure_dir(account) / "images"
            filepath = img_dir / filename

            if not filepath.exists():
                with open(filepath, "wb") as f:
                    for chunk in resp.iter_content(chunk_size=8192):
                        f.write(chunk)

            return f"images/{filename}"
        except Exception:
            return None

    def to_html(self, article: Dict, account: str) -> Optional[str]:
        """Convert article to standalone HTML with inline styles."""
        if not article.get("content_html"):
            return None

        title = article.get("title", "Untitled")
        author = article.get("author", "Unknown")
        date = article.get("date", "")
        url = article.get("url", "")
        content_html = article["content_html"]

        html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{self._escape_html(title)}</title>
    <style>
        body {{
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
            line-height: 1.8;
            color: #333;
            background: #fff;
        }}
        .article-header {{
            border-bottom: 2px solid #eee;
            padding-bottom: 15px;
            margin-bottom: 20px;
        }}
        .article-title {{
            font-size: 24px;
            font-weight: bold;
            margin: 0 0 10px 0;
            color: #1a1a1a;
        }}
        .article-meta {{
            font-size: 14px;
            color: #999;
        }}
        .article-meta a {{
            color: #576b95;
            text-decoration: none;
        }}
        .article-content {{
            font-size: 16px;
        }}
        .article-content img {{
            max-width: 100%;
            height: auto;
            border-radius: 4px;
        }}
        .article-content p {{
            margin: 10px 0;
        }}
    </style>
</head>
<body>
    <div class="article-header">
        <h1 class="article-title">{self._escape_html(title)}</h1>
        <div class="article-meta">
            <span>Author: {self._escape_html(author)}</span>
            {f'<span> | Date: {self._escape_html(date)}</span>' if date else ''}
            <br><a href="{self._escape_html(url)}" target="_blank">Original Link</a>
        </div>
    </div>
    <div class="article-content">
        {content_html}
    </div>
</body>
</html>"""
        return html

    def to_json(self, article: Dict) -> Optional[str]:
        """Convert article to JSON format."""
        import json
        data = {
            "title": article.get("title", ""),
            "author": article.get("author", ""),
            "date": article.get("date", ""),
            "url": article.get("url", ""),
            "snippet": article.get("snippet", ""),
            "content_text": article.get("content_text", ""),
            "images": article.get("images", []),
        }
        return json.dumps(data, indent=2, ensure_ascii=False)

    def to_text(self, article: Dict) -> Optional[str]:
        """Convert article to plain text format."""
        title = article.get("title", "Untitled")
        author = article.get("author", "Unknown")
        date = article.get("date", "")
        url = article.get("url", "")
        content = article.get("content_text", "")

        lines = [
            title,
            "=" * len(title),
            f"Author: {author}",
        ]
        if date:
            lines.append(f"Date: {date}")
        lines.append(f"URL: {url}")
        lines.append("")
        lines.append(content)
        return "\n".join(lines)

    def save_article(self, article: Dict, account: str, fmt: str = "markdown") -> Optional[str]:
        """Save article in the specified format. Returns the file path or None."""
        dir_path = self._ensure_dir(account)
        title = article.get("title", "untitled")
        safe_title = self._sanitize_filename(title)

        converters = {
            "markdown": (self.to_markdown, ".md"),
            "html": (self.to_html, ".html"),
            "json": (self.to_json, ".json"),
            "txt": (self.to_text, ".txt"),
        }

        if fmt not in converters:
            return None

        convert_fn, ext = converters[fmt]
        try:
            content = convert_fn(article, account)
        except TypeError:
            content = convert_fn(article)
        if content is None:
            return None

        filepath = dir_path / f"{safe_title}{ext}"
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)

        return str(filepath)

    @staticmethod
    def _escape_html(text: str) -> str:
        """Escape HTML special characters."""
        return (
            text.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace('"', "&quot;")
        )
