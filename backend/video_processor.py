import os
import subprocess
import logging

logger = logging.getLogger(__name__)

class VideoProcessor:
    """
    A utility class to handle video editing, mixing, scaling, and subtitle processing using FFmpeg.
    """
    
    def get_duration(self, file_path: str) -> float:
        """
        Uses ffprobe to determine the exact duration of an audio or video file.
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")

        cmd = [
            "ffprobe",
            "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            file_path
        ]
        
        logger.info(f"Running ffprobe to get duration of {file_path}")
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        duration_str = result.stdout.strip()
        
        try:
            return float(duration_str)
        except ValueError as e:
            logger.error(f"Failed to parse duration '{duration_str}' as float: {e}")
            raise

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
        
        Returns:
            bool: True if video generation succeeded, False otherwise.
        """
        try:
            # 1. Verify inputs
            if not os.path.exists(media_path):
                logger.error(f"Media file not found: {media_path}")
                return False
            if not os.path.exists(tts_audio_path):
                logger.error(f"TTS audio file not found: {tts_audio_path}")
                return False
            if not os.path.exists(subtitle_path):
                logger.error(f"Subtitle file not found: {subtitle_path}")
                return False

            # 2. Get duration of TTS audio
            duration = self.get_duration(tts_audio_path)
            logger.info(f"TTS audio duration: {duration:.3f} seconds")

            # 3. Escape subtitle path for Windows FFmpeg subtitles filter
            # Replace backslashes with forward slashes
            escaped_sub_path = subtitle_path.replace("\\", "/")
            # Escape the drive letter colon (e.g. C:/path -> C\:/path)
            escaped_sub_path = escaped_sub_path.replace(":", "\\:")

            # 4. Build command base and inputs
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

            # 5. Construct filter_complex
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

            # 6. Map streams and codec options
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

            # 7. Run command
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
