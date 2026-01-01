import sys
import os

# Asegurar que el directorio actual esté en el path de Python
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(current_dir)

from agents.parser_agent import parse_paper

def test_parser():
    print("Testing Parser Agent with PDF (NVIDIA Hosted API)...")
    
    # Ruta al PDF (ajustada a la ruta absoluta en tu sistema)
    pdf_path = r"c:\Users\gamur\OneDrive - UNIVERSIDAD DE LAS FUERZAS ARMADAS ESPE\SciMind\SciMind\Using LLM (Large Language Model) to Improve Efficiency.pdf"
    
    if not os.path.exists(pdf_path):
        print(f"ERROR: No se encontró el PDF en {pdf_path}")
        return

    state = {"pdf_path": pdf_path}
    
    try:
        result = parse_paper(state)
        content = result.get("parsed_content", "")
        
        # Guardar en un archivo Markdown para que el usuario pueda verlo cómodamente
        output_file = "PARSED_RESULT.md"
        with open(output_file, "w", encoding="utf-8") as f:
            f.write("# Parsed PDF Result (SciMind Test)\n\n")
            f.write(content)
        
        print("\n" + "="*50)
        print(f"RESULTADO guardado en: {os.path.abspath(output_file)}")
        print("="*50)
        print("PREVIEW (Primeros 500 caracteres):")
        print("-" * 30)
        print(content[:500] + "...")
        print("-" * 30)
        
        if "Error" not in content and len(content) > 100:
            print("\n✅ ¡El Parser Agent funcionó correctamente!")
        else:
            print("\n❌ El Parser Agent no pudo extraer el contenido.")
            
    except Exception as e:
        print(f"ERROR durante la ejecución: {e}")

if __name__ == "__main__":
    test_parser()
