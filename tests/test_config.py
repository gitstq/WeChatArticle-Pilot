"""Tests for the config module."""
import json
import os
import tempfile
from pathlib import Path
from unittest.mock import patch

import pytest

from wechat_article_pilot.config import (
    DEFAULT_CONFIG,
    is_exported,
    load_config,
    load_history,
    mark_exported,
    save_config,
    save_history,
)


class TestConfig:
    """Test configuration management."""

    def test_default_config_exists(self):
        """Default config should have expected keys."""
        assert "output_dir" in DEFAULT_CONFIG
        assert "format" in DEFAULT_CONFIG
        assert "concurrency" in DEFAULT_CONFIG
        assert "timeout" in DEFAULT_CONFIG

    def test_load_config_returns_defaults(self, tmp_path):
        """When no config file exists, return defaults."""
        with patch("wechat_article_pilot.config.CONFIG_FILE", tmp_path / "nonexistent.json"):
            with patch("wechat_article_pilot.config.CONFIG_DIR", tmp_path):
                config = load_config()
                assert config["output_dir"] == DEFAULT_CONFIG["output_dir"]
                assert config["format"] == DEFAULT_CONFIG["format"]

    def test_save_and_load_config(self, tmp_path):
        """Config should persist correctly."""
        config_file = tmp_path / "config.json"
        with patch("wechat_article_pilot.config.CONFIG_FILE", config_file):
            with patch("wechat_article_pilot.config.CONFIG_DIR", tmp_path):
                custom = {"output_dir": "/custom/path", "concurrency": 5}
                save_config(custom)
                loaded = load_config()
                assert loaded["output_dir"] == "/custom/path"
                assert loaded["concurrency"] == 5


class TestHistory:
    """Test export history management."""

    def test_empty_history(self, tmp_path):
        """History should be empty when no file exists."""
        with patch("wechat_article_pilot.config.HISTORY_FILE", tmp_path / "nonexistent.json"):
            with patch("wechat_article_pilot.config.CONFIG_DIR", tmp_path):
                history = load_history()
                assert history == {}

    def test_mark_and_check_exported(self, tmp_path):
        """Should mark articles as exported and check correctly."""
        history_file = tmp_path / "history.json"
        with patch("wechat_article_pilot.config.HISTORY_FILE", history_file):
            with patch("wechat_article_pilot.config.CONFIG_DIR", tmp_path):
                assert not is_exported("test_account", "https://example.com/article1")
                mark_exported("test_account", "https://example.com/article1")
                assert is_exported("test_account", "https://example.com/article1")
                assert not is_exported("test_account", "https://example.com/article2")
                assert not is_exported("other_account", "https://example.com/article1")

    def test_save_and_load_history(self, tmp_path):
        """History should persist correctly."""
        history_file = tmp_path / "history.json"
        with patch("wechat_article_pilot.config.HISTORY_FILE", history_file):
            with patch("wechat_article_pilot.config.CONFIG_DIR", tmp_path):
                mark_exported("acc1", "url1")
                mark_exported("acc1", "url2")
                mark_exported("acc2", "url3")

                history = load_history()
                assert len(history["acc1"]) == 2
                assert len(history["acc2"]) == 1
                assert "url1" in history["acc1"]
