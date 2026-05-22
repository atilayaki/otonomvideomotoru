import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
print(f"API Key loaded (first 5 chars): {api_key[:5] if api_key else 'None'}")

genai.configure(api_key=api_key)

print("\n--- Trying to list models ---")
try:
    for m in genai.list_models():
        print(f"Model: {m.name}, Supported Methods: {m.supported_generation_methods}")
except Exception as e:
    print(f"Error listing models: {e}")

print("\n--- Trying generate_content with gemini-1.5-flash ---")
try:
    model = genai.GenerativeModel("gemini-1.5-flash")
    resp = model.generate_content("Merhaba, nasılsın?")
    print(f"gemini-1.5-flash response: {resp.text}")
except Exception as e:
    print(f"gemini-1.5-flash failed: {e}")

print("\n--- Trying generate_content with gemini-pro ---")
try:
    model = genai.GenerativeModel("gemini-pro")
    resp = model.generate_content("Merhaba, nasılsın?")
    print(f"gemini-pro response: {resp.text}")
except Exception as e:
    print(f"gemini-pro failed: {e}")
