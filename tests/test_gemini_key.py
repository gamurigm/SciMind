import google.generativeai as genai
import os

def test_gemini_key():
    api_key = "AIzaSyA3H2_PK0Cv2ea2_sI6FR4x-Cox-ibLreM"
    
    print("Iniciando prueba de API Key de Gemini (Google)...")
    
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        response = model.generate_content("Hola, responde con una sola palabra.")
        
        print("\nSUCCESS: La API Key de Gemini es valida.")
        print(f"Respuesta del modelo: {response.text.strip()}")
        
    except Exception as e:
        print(f"\nERROR: La API Key de Gemini no parece funcionar.")
        print(f"Detalle del error: {str(e)}")

if __name__ == "__main__":
    test_gemini_key()
