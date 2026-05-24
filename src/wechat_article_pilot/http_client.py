"""
HTTP client with retry logic and session management.
"""

import time
from typing import Dict, Optional

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from .config import load_config


class HttpClient:
    """HTTP client with automatic retry, timeout, and custom headers."""

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or load_config()
        self.session = self._build_session()

    def _build_session(self) -> requests.Session:
        """Build a requests session with retry strategy."""
        session = requests.Session()
        retry_strategy = Retry(
            total=self.config.get("retry_max", 3),
            backoff_factor=self.config.get("retry_delay", 2),
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["GET", "POST"],
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("https://", adapter)
        session.mount("http://", adapter)
        session.headers.update({
            "User-Agent": self.config.get("user_agent", ""),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        })
        cookie = self.config.get("cookie", "")
        if cookie:
            session.headers["Cookie"] = cookie
        return session

    def get(self, url: str, params: Optional[Dict] = None, **kwargs) -> requests.Response:
        """Perform a GET request with timeout."""
        kwargs.setdefault("timeout", self.config.get("timeout", 30))
        response = self.session.get(url, params=params, **kwargs)
        response.raise_for_status()
        return response

    def post(self, url: str, data: Optional[Dict] = None, json: Optional[Dict] = None, **kwargs) -> requests.Response:
        """Perform a POST request with timeout."""
        kwargs.setdefault("timeout", self.config.get("timeout", 30))
        response = self.session.post(url, data=data, json=json, **kwargs)
        response.raise_for_status()
        return response

    def close(self):
        """Close the session."""
        self.session.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()
