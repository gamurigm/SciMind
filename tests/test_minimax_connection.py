from nim_client import get_base_client, MODELS
import sys

def test_minimax():
    print(f"Testing MiniMax-M2 with key mapped to 'minimax' model type...")
    try:
        client = get_base_client("minimax")
        model = MODELS["minimax"]
        
        print(f"Model ID: {model}")
        
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": "Hola MiniMax, ¿quién eres? Responde brevemente en español."}],
            max_tokens=100
        )
        
        print("\n--- Response ---")
        print(response.choices[0].message.content)
        print("------------------\n")
        print("Connection successful!")
        
    except Exception as e:
        print(f"\nError connecting to MiniMax-M2: {e}")
        sys.exit(1)

if __name__ == "__main__":
    test_minimax()
