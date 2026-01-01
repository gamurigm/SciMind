import sys
import os
from nim_client import get_base_client, get_parse_client, MODELS

# Force UTF-8 encoding for stdout
if os.name == 'nt':
    sys.stdout.reconfigure(encoding='utf-8')

def test_model(model_key, model_name, client):
    print(f"\n" + "="*50)
    print(f"Testing model: {model_key} ({model_name})")
    print("="*50)
    
    try:
        content = "Hello, respond with a very short sentence about your role."
        
        # Adjust for parsing model which expects multimodal/file
        if model_key == "parsing":
            print("Skipping text test for 'parsing' model (it requires document input).")
            return

        response = client.chat.completions.create(
            model=model_name,
            messages=[{"role": "user", "content": content}],
            temperature=0.5,
            max_tokens=300
        )
        
        message = response.choices[0].message
        print(f"Success!")
        
        if message.content:
            print(f"Content: {message.content.strip()}")
        
        if hasattr(message, 'reasoning_content') and message.reasoning_content:
            print(f"Reasoning: {message.reasoning_content.strip()[:300]}...")
        elif hasattr(message, 'reasoning') and message.reasoning:
             print(f"Reasoning: {message.reasoning.strip()[:300]}...")
        
        if not message.content and not (hasattr(message, 'reasoning_content') and message.reasoning_content):
            print("Warning: Received empty content and no reasoning.")

    except Exception as e:
        print(f"Error testing {model_key}: {e}")

def main():
    base_client = get_base_client()
    parse_client = get_parse_client()
    
    # Define which model to test. You can filter here if needed.
    to_test = ["thinking", "writing", "screening"] # skipping parsing for now
    
    for key in to_test:
        name = MODELS.get(key)
        if name:
            test_model(key, name, base_client)

if __name__ == "__main__":
    main()
