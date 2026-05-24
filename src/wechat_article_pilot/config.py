"""
Configuration management for WeChatArticle Pilot.
"""

import json
import os
from pathlib import Path
from typing import Any, Dict, Optional

DEFAULT_CONFIG = {
    "output_dir": "./output",
    "format": "markdown",
    "concurrency": 3,
    "timeout": 30,
    "retry_max": 3,
    "retry_delay": 2,
    "save_images": True,
    "dedup_enabled": True,
    "user_agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
    ),
    "cookie": "",
}

CONFIG_DIR = Path.home() / ".wechat-article-pilot"
CONFIG_FILE = CONFIG_DIR / "config.json"
HISTORY_FILE = CONFIG_DIR / "history.json"


def get_config_dir() -> Path:
    """Ensure and return the config directory."""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    return CONFIG_DIR


def load_config() -> Dict[str, Any]:
    """Load configuration from file, merging with defaults."""
    get_config_dir()
    config = DEFAULT_CONFIG.copy()
    if CONFIG_FILE.exists():
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                user_config = json.load(f)
                config.update(user_config)
        except (json.JSONDecodeError, IOError):
            pass
    return config


def save_config(config: Dict[str, Any]) -> None:
    """Save configuration to file."""
    get_config_dir()
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)


def load_history() -> Dict[str, set]:
    """Load export history for deduplication."""
    get_config_dir()
    if HISTORY_FILE.exists():
        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                return {k: set(v) for k, v in data.items()}
        except (json.JSONDecodeError, IOError):
            pass
    return {}


def save_history(history: Dict[str, set]) -> None:
    """Save export history to file."""
    get_config_dir()
    serializable = {k: list(v) for k, v in history.items()}
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(serializable, f, indent=2, ensure_ascii=False)


def is_exported(account: str, article_url: str) -> bool:
    """Check if an article has already been exported."""
    history = load_history()
    return article_url in history.get(account, set())


def mark_exported(account: str, article_url: str) -> None:
    """Mark an article as exported in history."""
    history = load_history()
    if account not in history:
        history[account] = set()
    history[account].add(article_url)
    save_history(history)
