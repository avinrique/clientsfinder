import requests
from urllib.parse import urlparse
from config import DIRECTORY_DOMAINS


def is_directory_url(url):
    """Check if a URL belongs to a directory/aggregator site."""
    if not url:
        return True
    try:
        domain = urlparse(url).netloc.lower()
        return any(d in domain for d in DIRECTORY_DOMAINS)
    except Exception:
        return True


def url_is_live(url, timeout=10):
    """Check if a URL actually resolves to a live website."""
    if not url:
        return False
    try:
        if not url.startswith("http"):
            url = "https://" + url
        resp = requests.head(url, timeout=timeout, allow_redirects=True)
        return resp.status_code < 400
    except requests.RequestException:
        try:
            resp = requests.get(url, timeout=timeout, allow_redirects=True)
            return resp.status_code < 400
        except requests.RequestException:
            return False


def has_real_website(url):
    """Return True only if the URL is a real website (not a directory listing)."""
    if not url or is_directory_url(url):
        return False
    return url_is_live(url)
