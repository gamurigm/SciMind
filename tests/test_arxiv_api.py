import urllib.request

# URL de la API de arXiv para buscar papers sobre quantum
url = "http://export.arxiv.org/api/query?search_query=all:quantum&start=0&max_results=5"

try:
    with urllib.request.urlopen(url) as response:
        data = response.read()
    
    result = data.decode('utf-8')
    print("✓ API de arXiv respondió correctamente\n")
    print("Primeros 1000 caracteres de la respuesta:")
    print("=" * 80)
    print(result[:1000])
    print("=" * 80)
    print(f"\nTamaño total de la respuesta: {len(result)} caracteres")
    
except Exception as e:
    print(f"✗ Error al consultar la API: {e}")
