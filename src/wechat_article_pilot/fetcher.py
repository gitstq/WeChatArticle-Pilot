"""
WeChat Official Account article fetcher.
Searches articles via WeChat Sogou (weixin.sogou.com) and fetches article content.
"""

import re
import time
from typing import Dict, List, Optional, Tuple
from urllib.parse import quote, urljoin

from bs4 import BeautifulSoup

from .http_client import HttpClient


class ArticleFetcher:
    """Fetch WeChat official account articles via Sogou WeChat search."""

    SOGOU_SEARCH_URL = "https://weixin.sogou.com/weixin"
    SOGOU_ACCOUNT_URL = "https://weixin.sogou.com/weixin"
    WECHAT_ARTICLE_PREFIX = "https://mp.weixin.qq.com/"

    def __init__(self, client: HttpClient):
        self.client = client

    def search_account(self, account_name: str) -> Optional[Dict]:
        """
        Search for a WeChat official account by name.
        Returns the first matching account info dict or None.
        """
        params = {
            "type": "1",  # 1 = search accounts
            "query": account_name,
            "s_from": "input",
            "ie": "utf8",
        }
        try:
            resp = self.client.get(self.SOGOU_SEARCH_URL, params=params)
            resp.encoding = "utf-8"
            soup = BeautifulSoup(resp.text, "lxml")

            # Find account entries in the search results
            account_items = soup.select("div.txt-box")
            if not account_items:
                return None

            item = account_items[0]
            # Extract account name
            name_tag = item.select_one("p.tit a")
            account_display_name = name_tag.get_text(strip=True) if name_tag else account_name

            # Extract account link (leads to the account page on Sogou)
            account_link = ""
            if name_tag and name_tag.get("href"):
                account_link = name_tag["href"]

            # Extract WeChat ID (微信号)
            wechat_id = ""
            info_tag = item.select_one("div.info")
            if info_tag:
                id_match = re.search(r"微信号：(\w+)", info_tag.get_text())
                if id_match:
                    wechat_id = id_match.group(1)

            # Extract account description
            description = ""
            desc_tag = item.select_one("p.tit")
            if desc_tag:
                description = desc_tag.get_text(strip=True)

            return {
                "name": account_display_name,
                "wechat_id": wechat_id,
                "link": account_link,
                "description": description,
            }
        except Exception:
            return None

    def get_account_articles(self, account_name: str, page: int = 1) -> List[Dict]:
        """
        Get article list from an account's page on Sogou.
        Returns a list of article info dicts.
        """
        params = {
            "type": "1",
            "query": account_name,
            "s_from": "input",
            "ie": "utf8",
            "page": page,
        }
        articles = []
        try:
            resp = self.client.get(self.SOGOU_ACCOUNT_URL, params=params)
            resp.encoding = "utf-8"
            soup = BeautifulSoup(resp.text, "lxml")

            # Find article entries
            news_items = soup.select("div.txt-box")
            for item in news_items:
                title_tag = item.select_one("h3 a")
                if not title_tag:
                    continue

                title = title_tag.get_text(strip=True)
                link = title_tag.get("href", "")

                # Extract snippet
                snippet = ""
                snippet_tag = item.select_one("p.txt-info")
                if snippet_tag:
                    snippet = snippet_tag.get_text(strip=True)

                # Extract date if available
                date_str = ""
                account_tag = item.select_one("div.s-p a.account")
                if account_tag:
                    date_str = account_tag.get_text(strip=True)

                if title and link:
                    articles.append({
                        "title": title,
                        "url": link,
                        "snippet": snippet,
                        "date": date_str,
                        "account": account_name,
                    })
        except Exception:
            pass

        return articles

    def fetch_article_content(self, url: str) -> Optional[Dict]:
        """
        Fetch the full content of a WeChat article.
        Returns a dict with title, author, date, content_html, content_text, images.
        """
        try:
            # Follow redirects to get the actual WeChat article URL
            resp = self.client.get(url, allow_redirects=True)
            resp.encoding = "utf-8"

            # Check if we landed on a WeChat article page
            if "mp.weixin.qq.com" not in resp.url and "weixin.sogou.com" in resp.url:
                # Try to extract the real link from Sogou redirect page
                soup = BeautifulSoup(resp.text, "lxml")
                real_link_tag = soup.select_one("a#url")
                if real_link_tag and real_link_tag.get("href"):
                    resp = self.client.get(real_link_tag["href"], allow_redirects=True)
                    resp.encoding = "utf-8"

            soup = BeautifulSoup(resp.text, "lxml")

            # Extract title
            title = ""
            title_tag = soup.select_one("#activity-name") or soup.select_one("h1.rich_media_title")
            if title_tag:
                title = title_tag.get_text(strip=True)

            # Extract author
            author = ""
            author_tag = soup.select_one("#js_name") or soup.select_one("a.rich_media_meta_link")
            if author_tag:
                author = author_tag.get_text(strip=True)

            # Extract publish date
            publish_date = ""
            date_tag = soup.select_one("#publish_time") or soup.select_one("em#publish_time")
            if date_tag:
                publish_date = date_tag.get_text(strip=True)

            # Extract main content
            content_html = ""
            content_tag = soup.select_one("#js_content") or soup.select_one("div.rich_media_content")
            if content_tag:
                content_html = str(content_tag)

            # Extract text content
            content_text = ""
            if content_tag:
                content_text = content_tag.get_text(separator="\n", strip=True)

            # Extract images
            images = []
            if content_tag:
                for img in content_tag.find_all("img"):
                    img_url = img.get("data-src") or img.get("src", "")
                    if img_url:
                        images.append(img_url)

            return {
                "title": title,
                "author": author,
                "date": publish_date,
                "url": resp.url,
                "content_html": content_html,
                "content_text": content_text,
                "images": images,
            }
        except Exception:
            return None

    def search_articles_by_keyword(self, keyword: str, page: int = 1) -> List[Dict]:
        """
        Search articles by keyword via Sogou WeChat search.
        Returns a list of article info dicts.
        """
        params = {
            "type": "2",  # 2 = search articles
            "query": keyword,
            "s_from": "input",
            "ie": "utf8",
            "page": page,
        }
        articles = []
        try:
            resp = self.client.get(self.SOGOU_SEARCH_URL, params=params)
            resp.encoding = "utf-8"
            soup = BeautifulSoup(resp.text, "lxml")

            news_items = soup.select("div.txt-box")
            for item in news_items:
                title_tag = item.select_one("h3 a")
                if not title_tag:
                    continue

                title = title_tag.get_text(strip=True)
                link = title_tag.get("href", "")

                snippet = ""
                snippet_tag = item.select_one("p.txt-info")
                if snippet_tag:
                    snippet = snippet_tag.get_text(strip=True)

                # Extract source account name
                account = ""
                account_tag = item.select_one("div.s-p a.account")
                if account_tag:
                    account = account_tag.get_text(strip=True)

                date_str = ""
                date_tag = item.select_one("div.s-p span.s2")
                if date_tag:
                    date_str = date_tag.get_text(strip=True)

                if title and link:
                    articles.append({
                        "title": title,
                        "url": link,
                        "snippet": snippet,
                        "date": date_str,
                        "account": account,
                    })
        except Exception:
            pass

        return articles
