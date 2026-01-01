import os
import base64
import requests
from dotenv import load_dotenv

load_dotenv()

def preview_parse_model(file_path):
    print(f"\n" + "="*50)
    print(f"Testing 'nemotron-parse' via NVIDIA Hosted API")
    print(f"File: {os.path.basename(file_path)}")
    print("="*50)

    api_key = os.getenv("NVDA_API_KEY")
    if not api_key:
        print("Error: NVDA_API_KEY not found in .env")
        return

    # Prepare head request to check if file exists and is readable
    if not os.path.exists(file_path):
        print(f"Error: File not found at {file_path}")
        return

    # Based on the documentation for nemotron-parse (vlm/parsing), 
    # it expects a specific multimodal format. 
    invoke_url = "https://integrate.api.nvidia.com/v1/chat/completions"

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Accept": "application/json"
    }

    # Re-trying with a more valid multimodal structure even if image is missing,
    # just to see if the structure is accepted or if it gives a 'missing image' error.
    payload = {
        "model": "nvidia/nemotron-parse",
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": "Describe this document."},
                    # In a real use case, we convert the PDF page to base64 image here:
                    # {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{base64_image}"}}
                ]
            }
        ],
        "temperature": 0.2,
        "max_tokens": 1000
    }

    print("Attempting to send a proper multimodal structure to nemotron-parse...")
    
    try:
        response = requests.post(invoke_url, headers=headers, json=payload)
        if response.status_code == 200:
            print("Success! Response:")
            print(response.json()['choices'][0]['message']['content'])
        else:
            print(f"Server returned status {response.status_code}")
            print(f"Error details: {response.text}")
            
            if "content" in response.text and "list" in response.text:
                 print("\nConfirmado: El modelo 'nemotron-parse' en la nube REQUIERE un formato de lista multimodal.")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    pdf_path = r"c:\Users\gamur\OneDrive - UNIVERSIDAD DE LAS FUERZAS ARMADAS ESPE\SciMind\SciMind\Using LLM (Large Language Model) to Improve Efficiency.pdf"
    preview_parse_model(pdf_path)
