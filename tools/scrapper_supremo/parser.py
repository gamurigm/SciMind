import re
from typing import List, Optional
from bs4 import BeautifulSoup
try:
    from markdownify import markdownify as mdify
    MARKDOWNIFY_AVAILABLE = True
except ImportError:
    MARKDOWNIFY_AVAILABLE = False


def chunk_markdown_by_headers(markdown: str) -> List[str]:
    """Split markdown into chunks using # and ## headers as boundaries.

    Falls back to returning the whole markdown if no headers found.
    """
    if not markdown:
        return []

    header_pattern = re.compile(r'^(# .+|## .+)$', re.MULTILINE)
    headers = [m.start() for m in header_pattern.finditer(markdown)] + [len(markdown)]
    if len(headers) <= 1:
        # No headers found — fallback simple sized chunks
        max_size = 2000
        return [markdown[i:i+max_size] for i in range(0, len(markdown), max_size)]

    chunks = []
    for i in range(len(headers)-1):
        chunk = markdown[headers[i]:headers[i+1]].strip()
        if chunk:
            chunks.append(chunk)

    return chunks


def html_to_markdown(html: str) -> str:
    """Extract main article content from HTML and convert to Markdown.

    Strategy:
    - Parse with BeautifulSoup
    - Remove script/style/nav/header/footer/aside elements
    - Prefer the <article> element if present, else <main> or <body>
    - Convert the resulting HTML fragment to Markdown using markdownify (if available)
      or simple text extraction (fallback).
    """
    if not html:
        return ""
    try:
        soup = BeautifulSoup(html, "html.parser")
        # 1. Detect main content block
        main = soup.find("article") or soup.find("main")
        if not main and soup.body:
            # Heurística: div/section más grande con texto
            candidates = []
            for tag in soup.body.find_all(["div", "section", "article", "main"], recursive=False):
                text = tag.get_text(separator=" ", strip=True)
                candidates.append((len(text), tag))
            if candidates:
                candidates.sort(key=lambda x: x[0], reverse=True)
                if candidates[0][0] > 200:
                    main = candidates[0][1]
        if not main:
            main = soup.body or soup

        # 2. Remove only script, style, nav, header, footer, aside
        for tag in main.find_all(["script", "style", "nav", "header", "footer", "aside"]):
            tag.decompose()

        # 4. Clean attributes: preserve src, alt, title, href, class for img and a tags
        for el in main.find_all(True):
            if el.name == "img":
                allowed = ["src", "alt", "title", "class"]
            elif el.name == "a":
                allowed = ["href", "title", "class"]
            else:
                allowed = ["class"] if "class" in el.attrs else []
            for attr in list(el.attrs.keys()):
                if attr not in allowed:
                    del el.attrs[attr]
        
        if MARKDOWNIFY_AVAILABLE:
            fragment = main.decode_contents() if main else html
            md = mdify(fragment, heading_style="ATX")
            md = re.sub(r"\n{3,}", "\n\n", md)
            # Remove any remaining HTML tags (embedded HTML) from the Markdown output
            md = re.sub(r'<[^>]+>', '', md)
            return md.strip()
        else:
            # Fallback for missing markdownify
            return main.get_text(separator="\n\n", strip=True)
            
    except Exception:
        text = re.sub(r"<[^>]+>", "", html)
        return text
