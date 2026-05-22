# VideoProcessor Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Implement a VideoProcessor class that automates rendering video/image media, TTS audio, subtitles, and background music into a final dikey video (1080x1920) using FFmpeg.

**Architecture:** A standalone Python module `video_processor.py` that utilizes `subprocess.run` to invoke `ffprobe` for duration parsing and `ffmpeg` for video assembly. It uses a filter complex to scale and blur the background to 1080x1920, scales the foreground to fit, overlays them, burns in `.ass` subtitles with path escaping, and optionally mixes in background music.

**Tech Stack:** Python 3, FFmpeg, FFprobe.

---

### Task 1: VideoProcessor Class Implementation

**Files:**
- Create: `backend/video_processor.py`

**Step 1: Write code structure and imports**

```python
import os
import subprocess
import logging

logger = logging.getLogger(__name__)
```

**Step 2: Implement get_duration method**

Uses `ffprobe` to determine the exact duration of the audio or video file.
```python
    def get_duration(self, file_path: str) -> float:
        """
        Uses ffprobe to determine the exact duration of an audio or video file in seconds.
        """
        cmd = [
            "ffprobe",
            "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            file_path
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        return float(result.stdout.strip())
```

**Step 3: Implement generate_video method with subtitle path escaping, filter graph, and audio mixing**

Properly escapes the subtitle path for Windows FFmpeg (`subtitles` filter), builds the complex command, executes it via `subprocess.run`, and returns success boolean.
```python
    def generate_video(
        self,
        media_path: str,
        is_video: bool,
        tts_audio_path: str,
        subtitle_path: str,
        output_path: str,
        bg_music_path: str = None,
        bg_music_volume: float = 0.15
    ) -> bool:
        """
        Generates a 1080x1920 video with a blurred background, scaled foreground,
        burned-in subtitles, and TTS mixed with background music.
        """
        try:
            # 1. Get TTS audio duration
            duration = self.get_duration(tts_audio_path)
            logger.info(f"TTS audio duration: {duration} seconds")

            # 2. Escape subtitle path for Windows FFmpeg subtitles filter
            # Replace backslashes with forward slashes
            escaped_sub_path = subtitle_path.replace("\\", "/")
            # Escape the drive letter colon (e.g. C:/path -> C\:/path)
            escaped_sub_path = escaped_sub_path.replace(":", "\\:")

            # 3. Build command base and inputs
            cmd = ["ffmpeg", "-y"]
            
            # Media input
            if is_video:
                cmd.extend(["-stream_loop", "-1", "-i", media_path])
            else:
                cmd.extend(["-loop", "1", "-i", media_path])
                
            # TTS input
            cmd.extend(["-i", tts_audio_path])
            
            # BG Music input
            mix_bg_music = bg_music_path and os.path.exists(bg_music_path)
            if mix_bg_music:
                cmd.extend(["-i", bg_music_path])

            # 4. Construct filter_complex
            # Scale background to 1080x1920 and boxblur
            # Scale foreground to decrease aspect ratio to fit 1080x1920
            # Overlay centered: (W-w)/2, (H-h)/2
            # Burn-in subtitles
            filter_parts = [
                "[0:v]scale=1080:1920,boxblur=20:10[bg]",
                "[0:v]scale=1080:1920:force_original_aspect_ratio=decrease[fg]",
                "[bg][fg]overlay=(W-w)/2:(H-h)/2[over]",
                f"[over]subtitles='{escaped_sub_path}'[v]"
            ]

            if mix_bg_music:
                # [2:a] is background music, [1:a] is TTS
                filter_parts.append(f"[2:a]volume={bg_music_volume}[bgm]")
                filter_parts.append(f"[1:a][bgm]amix=inputs=2:duration=first[a]")

            filter_complex_str = ";".join(filter_parts)
            cmd.extend(["-filter_complex", filter_complex_str])

            # 5. Map streams and codec options
            cmd.extend(["-map", "[v]"])
            if mix_bg_music:
                cmd.extend(["-map", "[a]"])
            else:
                cmd.extend(["-map", "1:a"])

            # Codec settings and output duration limit
            cmd.extend([
                "-c:v", "libx264",
                "-pix_fmt", "yuv420p",
                "-c:a", "aac",
                "-t", f"{duration:.3f}",
                output_path
            ])

            # 6. Run command
            logger.info(f"Running FFmpeg command: {' '.join(cmd)}")
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                logger.info("Video generated successfully.")
                return True
            else:
                logger.error(f"FFmpeg error (return code {result.returncode}):\n{result.stderr}")
                return False
                
        except Exception as e:
            logger.error(f"Exception during video generation: {e}")
            return False
```

---

### Task 2: Create and Execute Test Script

**Files:**
- Create: `backend/test_video.py`

**Step 1: Write the test_video.py script**

```python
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
        print(f"SUCCESS! Output generated at: {output}")
        print(f"Output file size: {os.path.getsize(output)} bytes")
        sys.exit(0)
    else:
        print("FAILED to generate video.")
        sys.exit(1)

if __name__ == "__main__":
    main()
```

**Step 2: Run the test script**

Run: `python backend/test_video.py`
Expected: SUCCESS! Output generated at: test_downloads/test_output.mp4.
