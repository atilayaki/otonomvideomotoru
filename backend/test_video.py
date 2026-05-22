import os
import sys

# Configure stdout and stderr to use UTF-8 to prevent encoding errors on Windows
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')

import logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

from video_processor import VideoProcessor

def main():
    print("Initializing VideoProcessor...")
    vp = VideoProcessor()
    
    media = "test_downloads/1tjjmsb.jpeg"
    tts_audio = "test_downloads/test_voice.mp3"
    subtitles = "test_downloads/test_subs.ass"
    output = "test_downloads/test_output.mp4"
    
    # Verify input paths exist
    for p in [media, tts_audio, subtitles]:
        if not os.path.exists(p):
            print(f"ERROR: Input file not found: {p}")
            sys.exit(1)
            
    # Clean up output if it already exists
    if os.path.exists(output):
        os.remove(output)
        print(f"Removed existing output file: {output}")
        
    print(f"Generating video from {media}...")
    success = vp.generate_video(
        media_path=media,
        is_video=False,
        tts_audio_path=tts_audio,
        subtitle_path=subtitles,
        output_path=output
    )
    
    if success and os.path.exists(output):
        print(f"\nSUCCESS! Output generated at: {output}")
        print(f"Output file size: {os.path.getsize(output)} bytes")
        sys.exit(0)
    else:
        print("\nFAILED to generate video.")
        sys.exit(1)

if __name__ == "__main__":
    main()
