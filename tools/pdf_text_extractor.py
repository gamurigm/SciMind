from pdfminer.high_level import extract_text
import os

def extract_pdf_text(pdf_path):
    """Extrae texto de un archivo PDF usando pdfminer.six."""
    if not os.path.isfile(pdf_path):
        raise FileNotFoundError(f"No se encontró el archivo: {pdf_path}")
    return extract_text(pdf_path)

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Uso: python pdf_text_extractor.py <ruta_pdf>")
        sys.exit(1)
    texto = extract_pdf_text(sys.argv[1])
    print(f"Longitud del texto extraído: {len(texto)} caracteres")
    print("Fragmento de texto extraído:")
    print(texto[:500])
    assert len(texto) > 0, "No se extrajo texto del PDF."
    print("Test de extracción de texto: OK")
