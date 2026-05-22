import os
import requests
import json
import pytest
from dotenv import load_dotenv

# Load env
load_dotenv()

API_KEY = "sk_d4b3e2be8606a5d5cd27278f7506bab58d707af4d620d001"

def test_fetch_voices():
    print("--- Fetching ElevenLabs Voices ---")
    url = "https://api.elevenlabs.io/v1/voices"
    headers = {
        "xi-api-key": API_KEY,
        "Content-Type": "application/json"
    }
    response = requests.get(url, headers=headers)
    if response.status_code in (401, 403):
        pytest.skip(f"ElevenLabs API Key is unauthorized or missing permissions: {response.text}")
    elif response.status_code != 200:
        print(f"Failed to fetch voices: {response.status_code} - {response.text}")
        assert False, "Failed to fetch voices"
    
    voices = response.json().get("voices", [])
    print(f"Total ElevenLabs voices found: {len(voices)}")
    for v in voices[:5]:
        print(f" - ID: {v['voice_id']}, Name: {v['name']}, Categories: {v.get('category')}")
    assert len(voices) > 0

def test_tts_with_timestamps():
    voice_id = "pNInz6obpgDQGcFmaJgB"
    print("\n--- Generating TTS with Timestamps ---")
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}/stream/with-timestamps"
    headers = {
        "xi-api-key": API_KEY,
        "Content-Type": "application/json"
    }
    payload = {
        "text": "Merhaba kanka, bu bir ElevenLabs test seslendirmesidir. Çok eğlenceli olacak!",
        "model_id": "eleven_multilingual_v2",
        "voice_settings": {
            "stability": 0.5,
            "similarity_boost": 0.75,
            "speed": 1.1
        }
    }
    
    # Request with streaming
    response = requests.post(url, json=payload, headers=headers, stream=True)
    if response.status_code != 200:
        print(f"Failed to generate TTS: {response.status_code} - {response.text}")
        return
    
    audio_data = bytearray()
    characters = []
    start_times = []
    end_times = []
    
    first_chunk_printed = False
    for line in response.iter_lines():
        if line:
            chunk = json.loads(line)
            if not first_chunk_printed:
                print("First chunk keys:", list(chunk.keys()))
                first_chunk_printed = True
            audio_b64 = chunk.get("audio_base64")
            if audio_b64:
                import base64
                audio_data.extend(base64.b64decode(audio_b64))
            
            alignment = chunk.get("alignment")
            if alignment:
                characters.extend(alignment.get("characters", []))
                start_times.extend(alignment.get("character_start_times_seconds", []))
                end_times.extend(alignment.get("character_end_times_seconds", []))
                
    # Save audio
    os.makedirs("test_downloads", exist_ok=True)
    audio_path = "test_downloads/elevenlabs_test.mp3"
    with open(audio_path, "wb") as f:
        f.write(audio_data)
        
    print(f"Saved audio to {audio_path} ({len(audio_data)} bytes)")
    print(f"Total alignment characters: {len(characters)}")
    
    # Run the character to word alignment logic
    words = []
    current_word_chars = []
    current_word_start = None
    previous_char_end = 0.0
    
    for char, start, end in zip(characters, start_times, end_times):
        if char.isspace():
            if current_word_chars:
                word_text = "".join(current_word_chars)
                words.append({
                    "text": word_text,
                    "start": current_word_start,
                    "end": previous_char_end
                })
                current_word_chars = []
                current_word_start = None
        else:
            if current_word_start is None:
                current_word_start = start
            current_word_chars.append(char)
            previous_char_end = end
            
    # Add final word
    if current_word_chars:
        word_text = "".join(current_word_chars)
        words.append({
            "text": word_text,
            "start": current_word_start,
            "end": previous_char_end
        })
        
    print("\nAligned Words:")
    for w in words[:15]:
        print(f"  Word: {w['text']:<15} | Start: {w['start']:.2f}s | End: {w['end']:.2f}s")
        
if __name__ == "__main__":
    # Use Adam's pre-made voice ID
    test_tts_with_timestamps()


