import argparse
import asyncio
import sys
import os
try:
    from .manager import ScraperManager
except (ImportError, SystemError):
    # Allow running script directly by adding package parent to sys.path
    PACKAGE_DIR = os.path.dirname(__file__)  # .../crawl4AI-agent-v2/scrapper_supremo
    CRAWL_ROOT = os.path.dirname(PACKAGE_DIR)  # .../crawl4AI-agent-v2
    if CRAWL_ROOT not in sys.path:
        sys.path.insert(0, CRAWL_ROOT)
    # Import the package by its folder name `scrapper_supremo`
    from scrapper_supremo.manager import ScraperManager


def build_parser():
    p = argparse.ArgumentParser(description="Scrapper Supremo CLI")
    p.add_argument("--method", choices=["single", "sequential", "sitemap", "recursive"], default="single", help="Crawling method")
    p.add_argument("--urls", nargs="*", help="One or more URLs (for single/sequential/recursive)")
    p.add_argument("--sitemap", help="Sitemap URL (for sitemap method)")
    p.add_argument("--max-depth", type=int, default=3, help="Max depth for recursive crawl")
    p.add_argument("--concurrency", type=int, default=4, help="Max concurrent sessions")
    p.add_argument("--http-only", action="store_true", help="Use simple HTTP requests instead of Playwright (no browser install required)")
    return p


def main(argv=None):
    argv = argv or sys.argv[1:]
    parser = build_parser()
    args = parser.parse_args(argv)

    manager = ScraperManager(max_concurrent=args.concurrency, http_only=args.http_only)
    try:
        if args.method == "single":
            if not args.urls or len(args.urls) != 1:
                print("Provide exactly one URL with --urls for method 'single'")
                return 2
            asyncio.run(manager.run_single(args.urls[0]))
        elif args.method == "sequential":
            if not args.urls:
                print("Provide URLs with --urls for method 'sequential'")
                return 2
            asyncio.run(manager.run_sequential(args.urls))
        elif args.method == "sitemap":
            if not args.sitemap:
                print("Provide a sitemap URL with --sitemap for method 'sitemap'")
                return 2
            asyncio.run(manager.run_sitemap(args.sitemap, max_concurrent=args.concurrency))
        elif args.method == "recursive":
            if not args.urls:
                print("Provide one or more start URLs with --urls for method 'recursive'")
                return 2
            asyncio.run(manager.run_recursive(args.urls, max_depth=args.max_depth, max_concurrent=args.concurrency))
        return 0
    finally:
        manager.close()


if __name__ == '__main__':
    sys.exit(main())
