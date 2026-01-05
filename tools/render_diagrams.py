
import os
import requests
import glob

# Configuration
PUML_DIR = r"c:\Users\gamur\OneDrive - UNIVERSIDAD DE LAS FUERZAS ARMADAS ESPE\SciMind\SciMind\docs\diagrams\puml"
PNG_DIR = PUML_DIR # Save in same dir
KROKI_URL = "https://kroki.io/plantuml/png"

def render_puml_to_png():
    puml_files = glob.glob(os.path.join(PUML_DIR, "*.puml"))
    print(f"Found {len(puml_files)} PlantUML files.")

    for puml_path in puml_files:
        filename = os.path.basename(puml_path)
        png_filename = filename.replace(".puml", ".png")
        png_path = os.path.join(PNG_DIR, png_filename)
        
        print(f"Rendering {filename}...")
        
        try:
            with open(puml_path, "r", encoding="utf-8") as f:
                puml_content = f.read()
            
            response = requests.post(KROKI_URL, data=puml_content)
            
            if response.status_code == 200:
                with open(png_path, "wb") as f:
                    f.write(response.content)
                print(f"  -> Saved to {png_filename}")
            else:
                print(f"  -> Error {response.status_code}: {response.text}")
                
        except Exception as e:
            print(f"  -> Failed: {e}")

if __name__ == "__main__":
    render_puml_to_png()
