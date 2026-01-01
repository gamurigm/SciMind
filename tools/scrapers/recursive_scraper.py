"""
Recursive scraper for ai.pydantic.dev (simple, depth-limited).

Usage:
    python tools/scrapers/recursive_scraper.py https://ai.pydantic.dev/logfire/ --depth 1

Requirements:
    pip install requests beautifulsoup4

This script saves pages as Markdown-like text files under docs/pydantic_ai/<slug>/.md
It is intentionally simple: converts HTML to plain text using BeautifulSoup.get_text().
"""
import sys
import os
import re
import argparse
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup


def normalize_slug(url):
    p = urlparse(url)
    slug = p.path.strip('/').replace('/', '_') or 'index'
    if p.query:
        slug += '_' + re.sub(r'[^a-zA-Z0-9]', '_', p.query)
    return slug


def same_domain(seed_domain, url):
    try:
        return urlparse(url).netloc == seed_domain
    except Exception:
        return False


def scrape(seed, out_dir, max_depth=1, limit=100):
    os.makedirs(out_dir, exist_ok=True)
    visited = set()
    to_visit = [(seed, 0)]
    domain = urlparse(seed).netloc
    saved = 0

    while to_visit and saved < limit:
        url, depth = to_visit.pop(0)
        if url in visited or depth > max_depth:
            continue
        visited.add(url)
        try:
            resp = requests.get(url, timeout=15)
            resp.raise_for_status()
            html = resp.text
        except Exception as e:
            print(f"Failed to fetch {url}: {e}")
            continue

        soup = BeautifulSoup(html, 'html.parser')
        text = soup.get_text(separator='\n')

        slug = normalize_slug(url)
        fname = os.path.join(out_dir, f"{slug}.md")
        with open(fname, 'w', encoding='utf-8') as f:
            f.write(f"<!-- Source: {url} -->\n\n")
            f.write(text)
        print(f"Saved {url} -> {fname}")
        saved += 1

        if depth < max_depth:
            # find internal links
            for a in soup.find_all('a', href=True):
                href = a['href']
                if href.startswith('#'):
                    continue
                next_url = urljoin(url, href)
                if same_domain(domain, next_url) and next_url not in visited:
                    # Only follow paths under /logfire/ if seed path contains that
                    seed_path = urlparse(seed).path
                    if seed_path and next_url.startswith(urljoin(f"{urlparse(seed).scheme}://{domain}", seed_path)):
                        to_visit.append((next_url, depth + 1))
                    elif not seed_path:
                        to_visit.append((next_url, depth + 1))

    print(f"Scraping complete. Pages saved: {saved}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('seed', help='Seed URL to start scraping')
    parser.add_argument('--depth', type=int, default=1, help='Max recursion depth')
    parser.add_argument('--out', default='docs/pydantic_ai/logfire', help='Output directory')
    parser.add_argument('--limit', type=int, default=100, help='Max pages to save')
    args = parser.parse_args()
    scrape(args.seed, args.out, max_depth=args.depth, limit=args.limit)
