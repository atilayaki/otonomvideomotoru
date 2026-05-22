import os
import sys
from dotenv import load_dotenv

# Configure stdout and stderr to use UTF-8 to prevent encoding errors on Windows
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')

# Load environment variables from .env file
load_dotenv()

from gemini_client import GeminiClient

def test_gemini_client():
    print("Initializing GeminiClient...")
    # Initialize with default API key lookup
    client = GeminiClient()
    
    sample_title = "My cat fell off the couch and looked at me like I pushed him."
    print(f"Generating script for title: '{sample_title}'")
    
    script = client.generate_script(sample_title)
    print("\nGenerated Script:")
    print("-" * 40)
    print(script)
    print("-" * 40)
    
    # Assertions to verify basic structure and fallback mechanism works
    assert isinstance(script, str), "Script should be a string"
    assert len(script) > 0, "Script should not be empty"
    
    # Test fallback behavior explicitly by passing a bad key
    print("\nTesting fallback behavior with invalid API key...")
    fallback_client = GeminiClient(api_key="INVALID_KEY_FOR_TESTING")
    fallback_script = fallback_client.generate_script(sample_title)
    print("\nFallback Script:")
    print("-" * 40)
    print(fallback_script)
    print("-" * 40)
    
    assert isinstance(fallback_script, str), "Fallback script should be a string"
    assert len(fallback_script) > 0, "Fallback script should not be empty"
    print("\nAll checks passed successfully!")

if __name__ == "__main__":
    test_gemini_client()
