import os
import time
import google.generativeai as genai

env_path = os.path.join(os.getcwd(), ".env")
api_key = None
if os.path.exists(env_path):
    with open(env_path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip().startswith("GEMINI_API_KEY="):
                api_key = line.strip().split("=", 1)[1].strip()

print(f"Using API key: {api_key[:10]}...")
genai.configure(api_key=api_key)

real_file_path = os.path.join("temp", "1r4jnof", "1r4jnof.jpeg")
print("Does file exist?", os.path.exists(real_file_path))

try:
    print(f"Uploading real file: {real_file_path} ...")
    uploaded_file = genai.upload_file(real_file_path)
    print(f"Upload successful! File name: {uploaded_file.name}, State: {uploaded_file.state}")
    
    # Try to delete it
    print("Deleting file...")
    genai.delete_file(uploaded_file.name)
    print("Delete successful!")
except Exception as e:
    print(f"An error occurred: {e}")
