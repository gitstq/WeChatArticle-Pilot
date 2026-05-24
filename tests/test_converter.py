"""Tests for the converter module."""
import json
import os
from pathlib import Path

import pytest

from wechat_article_pilot.converter import ContentConverter


@pytest.fixture
def sample_article():
    """Create a sample article dict for testing."""
    return {
        "title": "Test Article 标题",
        "author": "Test Author 测试作者",
        "date": "2025-01-15",
        "url": "https://mp.weixin.qq.com/s/test123",
        "snippet": "This is a test article snippet.",
        "content_html": """
        <div>
            <h2>Section 1</h2>
            <p>This is <strong>bold</strong> and <em>italic</em> text.</p>
            <p>Here is a <a href="https://example.com">link</a>.</p>
            <img src="https://example.com/image1.jpg" alt="test image" />
            <ul>
                <li>Item 1</li>
                <li>Item 2</li>
            </ul>
            <blockquote>This is a quote</blockquote>
            <pre><code>print("hello world")</code></pre>
        </div>
        """,
        "content_text": "Section 1\nThis is bold and italic text.\nHere is a link.\nItem 1\nItem 2\nThis is a quote\nprint(\"hello world\")",
        "images": ["https://example.com/image1.jpg"],
    }


@pytest.fixture
def converter(tmp_path):
    """Create a ContentConverter with temp output directory."""
    return ContentConverter(output_dir=str(tmp_path), save_images=False)


class TestSanitizeFilename:
    """Test filename sanitization."""

    def test_basic_sanitization(self, converter):
        assert converter._sanitize_filename("hello world") == "hello_world"

    def test_special_chars_removed(self, converter):
        result = converter._sanitize_filename('file/name\\with*bad?chars:"<>|')
        assert "/" not in result
        assert "\\" not in result
        assert "*" not in result

    def test_truncation(self, converter):
        long_name = "a" * 100
        result = converter._sanitize_filename(long_name, max_length=20)
        assert len(result) <= 20

    def test_empty_string(self, converter):
        assert converter._sanitize_filename("") == "untitled"


class TestMarkdownConversion:
    """Test Markdown conversion."""

    def test_to_markdown_returns_content(self, converter, sample_article):
        result = converter.to_markdown(sample_article, "test_account")
        assert result is not None
        assert "# Test Article 标题" in result
        assert "Test Author 测试作者" in result
        assert "**bold**" in result
        assert "*italic*" in result
        assert "Item 1" in result
        assert "> This is a quote" in result

    def test_to_markdown_empty_html(self, converter):
        article = {"content_html": "", "title": "Test"}
        result = converter.to_markdown(article, "test")
        assert result is None


class TestHtmlConversion:
    """Test HTML conversion."""

    def test_to_html_returns_valid_html(self, converter, sample_article):
        result = converter.to_html(sample_article, "test_account")
        assert result is not None
        assert "<!DOCTYPE html>" in result
        assert "Test Article 标题" in result
        assert "Test Author 测试作者" in result
        assert "</html>" in result

    def test_to_html_empty(self, converter):
        article = {"content_html": "", "title": "Test"}
        result = converter.to_html(article, "test")
        assert result is None


class TestJsonConversion:
    """Test JSON conversion."""

    def test_to_json_returns_valid_json(self, converter, sample_article):
        result = converter.to_json(sample_article)
        assert result is not None
        data = json.loads(result)
        assert data["title"] == "Test Article 标题"
        assert data["author"] == "Test Author 测试作者"
        assert "image1.jpg" in data["images"][0]


class TestTextConversion:
    """Test plain text conversion."""

    def test_to_text_returns_content(self, converter, sample_article):
        result = converter.to_text(sample_article)
        assert result is not None
        assert "Test Article 标题" in result
        assert "Test Author 测试作者" in result
        assert "bold and italic text" in result


class TestSaveArticle:
    """Test article saving."""

    def test_save_markdown(self, converter, sample_article, tmp_path):
        filepath = converter.save_article(sample_article, "test_account", "markdown")
        assert filepath is not None
        assert Path(filepath).exists()
        assert filepath.endswith(".md")

    def test_save_html(self, converter, sample_article, tmp_path):
        filepath = converter.save_article(sample_article, "test_account", "html")
        assert filepath is not None
        assert Path(filepath).exists()
        assert filepath.endswith(".html")

    def test_save_json(self, converter, sample_article, tmp_path):
        filepath = converter.save_article(sample_article, "test_account", "json")
        assert filepath is not None
        assert Path(filepath).exists()
        assert filepath.endswith(".json")

    def test_save_txt(self, converter, sample_article, tmp_path):
        filepath = converter.save_article(sample_article, "test_account", "txt")
        assert filepath is not None
        assert Path(filepath).exists()
        assert filepath.endswith(".txt")

    def test_save_creates_account_dir(self, converter, sample_article, tmp_path):
        converter.save_article(sample_article, "my_account", "markdown")
        assert (tmp_path / "my_account").exists()

    def test_save_invalid_format(self, converter, sample_article):
        filepath = converter.save_article(sample_article, "test", "invalid")
        assert filepath is None


class TestHtmlEscaping:
    """Test HTML escaping."""

    def test_escape_html(self):
        result = ContentConverter._escape_html("<script>alert('xss')</script>")
        assert "&lt;script&gt;" in result
        assert "&lt;/script&gt;" in result
        assert "alert" in result
        assert ContentConverter._escape_html("a & b") == "a &amp; b"
