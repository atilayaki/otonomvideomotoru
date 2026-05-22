import os
import sys
from dotenv import load_dotenv

# Load env variables
load_dotenv()

# Configure stdout and stderr to use UTF-8 to prevent encoding errors on Windows
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')

from tts_client import TTSClient

def test_tts_client():
    print("Initializing TTSClient...")
    client = TTSClient()
    
    # 1. List voices
    voices = client.list_voices()
    print("Available voices:")
    for v in voices:
        print(f" - {v['id']}: {v['name']}")
    
    assert len(voices) > 0, "Voices list should not be empty"
    
    # 2. Paths
    output_audio = "test_downloads/test_voice.mp3"
    output_ass = "test_downloads/test_subs.ass"
    
    # Clean up previous test files if they exist
    if os.path.exists(output_audio):
        os.remove(output_audio)
    if os.path.exists(output_ass):
        os.remove(output_ass)
        
    # 3. Generate audio and subtitles for Edge-TTS
    test_text = "This is a humorous script for a short video automation tool."
    test_voice = "en-US-GuyNeural"
    
    print(f"\nGenerating audio and subtitles for Edge-TTS voice: {test_voice}")
    print(f"Text: '{test_text}'")
    
    client.generate_audio_and_subtitles(
        text=test_text,
        voice=test_voice,
        output_audio_path=output_audio,
        output_ass_path=output_ass
    )
    
    # 4. Assert files exist and are non-empty
    assert os.path.exists(output_audio), f"Edge-TTS Audio file {output_audio} was not created"
    assert os.path.exists(output_ass), f"Edge-TTS Subtitle file {output_ass} was not created"
    
    audio_size = os.path.getsize(output_audio)
    ass_size = os.path.getsize(output_ass)
    
    print(f"Successfully generated Edge-TTS:")
    print(f" - Audio file: {output_audio} ({audio_size} bytes)")
    print(f" - Subtitle file: {output_ass} ({ass_size} bytes)")
    
    assert audio_size > 0, "Edge-TTS Audio file is empty"
    assert ass_size > 0, "Edge-TTS Subtitle file is empty"

    # Test ElevenLabs (Adam)
    el_audio = "test_downloads/test_voice_el.mp3"
    el_ass = "test_downloads/test_subs_el.ass"
    if os.path.exists(el_audio): os.remove(el_audio)
    if os.path.exists(el_ass): os.remove(el_ass)

    print(f"\nGenerating audio and subtitles for ElevenLabs voice: eleven:pNInz6obpgDQGcFmaJgB")
    client.generate_audio_and_subtitles(
        text="Merhaba kanka, bu bir test yayınıdır.",
        voice="eleven:pNInz6obpgDQGcFmaJgB",
        output_audio_path=el_audio,
        output_ass_path=el_ass,
        model_id="eleven_multilingual_v2",
        stability=0.5,
        similarity_boost=0.75,
        speed=1.1
    )

    assert os.path.exists(el_audio), "ElevenLabs Audio file was not created"
    assert os.path.exists(el_ass), "ElevenLabs Subtitle file was not created"
    assert os.path.getsize(el_audio) > 0, "ElevenLabs Audio file is empty"
    assert os.path.getsize(el_ass) > 0, "ElevenLabs Subtitle file is empty"
    print(f"Successfully generated ElevenLabs: {el_audio} ({os.path.getsize(el_audio)} bytes)")
    
    # 5. Verify ASS content format
    with open(output_ass, "r", encoding="utf-8") as f:
        ass_lines = f.readlines()
        
    # Let's inspect some lines
    print("\nVerifying ASS structure and highlighting...")
    
    # Check headers
    has_script_info = any("[Script Info]" in line for line in ass_lines)
    has_styles = any("[V4+ Styles]" in line for line in ass_lines)
    has_events = any("[Events]" in line for line in ass_lines)
    
    assert has_script_info, "ASS missing [Script Info] section"
    assert has_styles, "ASS missing [V4+ Styles] section"
    assert has_events, "ASS missing [Events] section"
    
    # Check dialogues and active word highlight tag {\c&H33FF33&}
    dialogue_lines = [line for line in ass_lines if line.startswith("Dialogue:")]
    assert len(dialogue_lines) > 0, "No dialogue entries found in ASS file"
    
    # Verify highlights exist
    has_highlight = any(r"{\c&H33FF33&}" in line for line in dialogue_lines)
    has_reset = any(r"{\c}" in line for line in dialogue_lines)
    
    assert has_highlight, "Highlight tag {\\c&H33FF33&} not found in Dialogue lines"
    assert has_reset, "Reset tag {\\c} not found in Dialogue lines"
    
    print("Example dialogue entries from ASS file:")
    for line in dialogue_lines[:5]:
        print("  ", line.strip())
        
    print("\nAll tests passed successfully!")

if __name__ == "__main__":
    test_tts_client()
