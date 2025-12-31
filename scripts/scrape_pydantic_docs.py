"""
Script to scrape documentation from pydantic.dev URLs and save as markdown files.
"""
import requests
from bs4 import BeautifulSoup
import os
from pathlib import Path
import re
from urllib.parse import urlparse

# URLs to scrape
URLS = [
    "https://ai.pydantic.dev/examples/rag/",
    "https://ai.pydantic.dev/examples/stream-markdown/",
    "https://ai.pydantic.dev/multi-agent-applications/#agent-delegation-and-dependencies",
    "https://ai.pydantic.dev/tools/#registering-function-tools-via-decorator",
    "https://ai.pydantic.dev/graph/",
]

OUTPUT_DIR = Path(__file__).parent.parent / "docs" / "pydantic_ai"

def sanitize_filename(url: str) -> str:
    """Convert URL to a safe filename."""
    parsed = urlparse(url)
    path = parsed.path.strip('/').replace('/', '_')
    fragment = parsed.fragment.replace('-', '_') if parsed.fragment else ""
    
    if fragment:
        filename = f"{path}_{fragment}.md"
    else:
        filename = f"{path}.md"
    
    # Clean up filename
    filename = re.sub(r'[^\w\-_\.]', '_', filename)
    return filename

def extract_content(soup: BeautifulSoup) -> str:
    """Extract main content from the page."""
    # Try to find the main content area
    # Common selectors for documentation sites
    selectors = [
        'main',
        'article',
        '.content',
        '#content',
        '.documentation',
        '.docs-content',
        '[role="main"]',
    ]
    
    content = None
    for selector in selectors:
        content = soup.select_one(selector)
        if content:
            break
    
    if not content:
        # Fallback to body
        content = soup.find('body')
    
    if not content:
        return ""
    
    # Remove script and style elements
    for script in content(["script", "style", "nav", "header", "footer", "aside"]):
        script.decompose()
    
    # Get text
    text = content.get_text(separator='\n', strip=True)
    
    # Clean up multiple newlines
    text = re.sub(r'\n{3,}', '\n\n', text)
    
    return text.strip()

def scrape_url(url: str) -> tuple[str, str]:
    """Scrape a URL and return (filename, content)."""
    print(f"Scraping: {url}")
    
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Get title
        title = soup.find('title')
        title_text = title.get_text() if title else url
        
        # Extract content
        content = extract_content(soup)
        
        # Format as markdown
        markdown = f"# {title_text}\n\n"
        markdown += f"**Source URL:** {url}\n\n"
        markdown += "---\n\n"
        markdown += content
        
        filename = sanitize_filename(url)
        
        return filename, markdown
        
    except Exception as e:
        print(f"Error scraping {url}: {e}")
        return None, None

def main():
    """Main scraping function."""
    # Create output directory
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    print(f"Output directory: {OUTPUT_DIR}")
    print(f"Scraping {len(URLS)} URLs...\n")
    
    results = []
    
    for url in URLS:
        filename, content = scrape_url(url)
        if filename and content:
            filepath = OUTPUT_DIR / filename
            filepath.write_text(content, encoding='utf-8')
            print(f"[OK] Saved: {filename}")
            results.append((filename, url))
        else:
            print(f"[FAILED] Failed: {url}")
        print()
    
    # Create index file
    index_content = "# Pydantic AI Documentation\n\n"
    index_content += "This directory contains scraped documentation from pydantic.dev.\n\n"
    index_content += "## Files\n\n"
    
    for filename, url in results:
        index_content += f"- [{filename}](./{filename}) - [Source]({url})\n"
    
    index_path = OUTPUT_DIR / "README.md"
    index_path.write_text(index_content, encoding='utf-8')
    print(f"[OK] Created index: README.md")
    
    print(f"\n[OK] Scraping complete! {len(results)}/{len(URLS)} URLs scraped successfully.")

if __name__ == "__main__":
    main()

