from nim_client import get_base_client, MODELS

def test_thinking_model():
    client = get_base_client()
    model = MODELS["thinking"]
    print(f"Testing model: {model}")
    
    try:
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": "What are the 3 main steps to conduct a Systematic Literature Review?"}],
            temperature=0.6,
            max_tokens=500
        )
        print("\n--- Model Response ---")
        message = response.choices[0].message
        print(f"Content: {message.content}")
        print(f"Reasoning: {getattr(message, 'reasoning', 'N/A')}")
        print(f"Reasoning Content: {getattr(message, 'reasoning_content', 'N/A')}")
        print(f"Full Message: {message}")
        print("\n--- End of Response ---")
    except Exception as e:
        print(f"Error connecting to NVIDIA NIM: {e}")

if __name__ == "__main__":
    test_thinking_model()
