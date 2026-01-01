import arxiv
client = arxiv.Client()
search = arxiv.Search(query="AI", max_results=1)
results = list(client.results(search))
if results:
    r = results[0]
    print(f"Title: {r.title}")
    print(f"URL: {r.pdf_url}")
    print(f"Published: {r.published}")
    print(f"Authors: {[a.name for a in r.authors]}")
else:
    print("No results")
