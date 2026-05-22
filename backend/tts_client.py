import os
import asyncio
import edge_tts

class TTSClient:
    """
    Client for Text-to-Speech generation using edge-tts.
    """
    def __init__(self):
        self.elevenlabs_api_key = os.getenv("ELEVENLABS_API_KEY")

    def list_voices(self) -> list[dict[str, str]]:
        """
        Returns a list of available voices combining Edge-TTS and ElevenLabs.
        """
        voices = [
            {"id": "tr-TR-AhmetNeural", "name": "Ahmet - Edge-TTS (TR-Male)", "provider": "edge"},
            {"id": "tr-TR-EmelNeural", "name": "Emel - Edge-TTS (TR-Female)", "provider": "edge"},
            {"id": "en-US-GuyNeural", "name": "Guy - Edge-TTS (EN-Male)", "provider": "edge"},
            {"id": "en-US-AvaNeural", "name": "Ava - Edge-TTS (EN-Female)", "provider": "edge"},
        ]

        default_eleven_voices = [
            {"id": "eleven:U4KPaRLbOdd04MV6u3ZF", "name": "Özel Ses - ElevenLabs (U4KPaRLbOdd04MV6u3ZF)", "provider": "eleven"},
            {"id": "eleven:pNInz6obpgDQGcFmaJgB", "name": "Adam - ElevenLabs (Male)", "provider": "eleven"},
            {"id": "eleven:2EiwWnXFnvU5JabPnv8n", "name": "Clyde - ElevenLabs (Male)", "provider": "eleven"},
            {"id": "eleven:9BowKbMvPCf91G1pYnU1", "name": "Drew - ElevenLabs (Male)", "provider": "eleven"},
            {"id": "eleven:21m00Tcm4TlvDq8ikWAM", "name": "Rachel - ElevenLabs (Female)", "provider": "eleven"},
        ]

        if self.elevenlabs_api_key:
            try:
                import requests
                headers = {
                    "xi-api-key": self.elevenlabs_api_key,
                    "Content-Type": "application/json"
                }
                response = requests.get("https://api.elevenlabs.io/v1/voices", headers=headers, timeout=5)
                if response.status_code == 200:
                    data = response.json()
                    fetched_voices = []
                    for v in data.get("voices", []):
                        fetched_voices.append({
                            "id": f"eleven:{v['voice_id']}",
                            "name": f"{v['name']} - ElevenLabs ({v.get('category', 'Custom')})",
                            "provider": "eleven"
                        })
                    if fetched_voices:
                        voices.extend(fetched_voices)
                    else:
                        voices.extend(default_eleven_voices)
                else:
                    voices.extend(default_eleven_voices)
            except Exception as e:
                print(f"Error fetching ElevenLabs voices: {e}. Using defaults.")
                voices.extend(default_eleven_voices)
        else:
            voices.extend(default_eleven_voices)

        return voices

    def generate_audio_and_subtitles(
        self, text: str, voice: str, output_audio_path: str, output_ass_path: str, rate: str = "+20%",
        model_id: str = "eleven_multilingual_v2", stability: float = 0.5, similarity_boost: float = 0.75,
        speed: float = None
    ) -> None:
        """
        Generates TTS audio and synchronized ASS subtitles with word-by-word highlights.
        Supports both Edge-TTS and ElevenLabs.
        """
        if voice.startswith("eleven:"):
            voice_id = voice.replace("eleven:", "")
            
            # Map rate to speed if speed is not passed
            if speed is None:
                speed = 1.0
                if rate:
                    rate = rate.strip()
                    if rate.endswith("%"):
                        try:
                            val = float(rate[:-1].replace("+", ""))
                            speed = 1.0 + (val / 200.0)
                            speed = max(0.7, min(1.2, speed))
                        except Exception:
                            speed = 1.1
            
            try:
                self._generate_elevenlabs(
                    text=text,
                    voice_id=voice_id,
                    output_audio_path=output_audio_path,
                    output_ass_path=output_ass_path,
                    model_id=model_id,
                    stability=stability,
                    similarity_boost=similarity_boost,
                    speed=speed
                )
            except Exception as e:
                print(f"ElevenLabs failed: {e}. Falling back to Edge-TTS AhmetNeural.")
                asyncio.run(self._generate_async(text, "tr-TR-AhmetNeural", output_audio_path, output_ass_path, rate))
        else:
            # Normalize Edge voice ID (remove 'edge:' prefix if present)
            edge_voice = voice.replace("edge:", "")
            asyncio.run(self._generate_async(text, edge_voice, output_audio_path, output_ass_path, rate))

    async def _generate_async(
        self, text: str, voice: str, output_audio_path: str, output_ass_path: str, rate: str = "+20%"
    ) -> None:
        # Create output directories if they don't exist
        audio_dir = os.path.dirname(output_audio_path)
        if audio_dir:
            os.makedirs(audio_dir, exist_ok=True)
        ass_dir = os.path.dirname(output_ass_path)
        if ass_dir:
            os.makedirs(ass_dir, exist_ok=True)

        # Clean up multiple periods (e.g. '...' or '..') to space to prevent long pauses/gaps
        import re
        cleaned_text = re.sub(r'\.{2,}', ' ', text)
        cleaned_text = re.sub(r'\s+', ' ', cleaned_text).strip()

        communicate = edge_tts.Communicate(cleaned_text, voice, rate=rate, boundary="WordBoundary")
        words = []

        # Open and write the audio file in binary mode
        with open(output_audio_path, "wb") as audio_file:
            async for chunk in communicate.stream():
                if chunk["type"] == "audio":
                    audio_file.write(chunk["data"])
                elif chunk["type"] == "WordBoundary":
                    # offset and duration are in 100-nanosecond units (ticks)
                    # 1 tick = 10^-7 seconds
                    offset_ticks = chunk["offset"]
                    duration_ticks = chunk["duration"]
                    word_text = chunk["text"]
                    
                    start_sec = offset_ticks / 10000000.0
                    end_sec = (offset_ticks + duration_ticks) / 10000000.0
                    
                    words.append({
                        "text": word_text,
                        "start": start_sec,
                        "end": end_sec
                    })

        # Generate the ASS file content
        ass_content = self._create_ass_content(words)
        
        with open(output_ass_path, "w", encoding="utf-8") as ass_file:
            ass_file.write(ass_content)

    def _create_ass_content(self, words: list[dict]) -> str:
        """
        Converts the list of words into ASS file content with word highlighting.
        """
        # 1. Group words into phrases of 3-4 words
        phrases = self._group_into_phrases(words)
        
        # 2. Build the ASS header
        header = (
            "[Script Info]\n"
            "; Script generated by Antigravity TTS Client\n"
            "Title: Dynamic Subtitles\n"
            "ScriptType: v4.00+\n"
            "PlayResX: 1920\n"
            "PlayResY: 1080\n"
            "WrapStyle: 0\n"
            "ScaledBorderAndShadow: yes\n\n"
            "[V4+ Styles]\n"
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
            "Style: Default,Arial,64,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,3,1,2,10,10,120,1\n\n"
            "[Events]\n"
            "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
        )
        
        events = []
        for phrase in phrases:
            for word_idx, active_word in enumerate(phrase):
                start_sec = active_word["start"]
                # Determine end time: start of next word in the phrase, or end of active word if it's the last word
                if word_idx < len(phrase) - 1:
                    end_sec = phrase[word_idx + 1]["start"]
                else:
                    end_sec = active_word["end"]
                
                # Safeguard against zero/negative duration
                if end_sec <= start_sec:
                    end_sec = start_sec + 0.1
                
                start_str = self._format_timestamp(start_sec)
                end_str = self._format_timestamp(end_sec)
                
                # Format text with highlighted active word
                line_parts = []
                for idx, w in enumerate(phrase):
                    w_text = w["text"]
                    if idx == word_idx:
                        line_parts.append(f"{{\\c&H33FF33&}}{w_text}{{\\c}}")
                    else:
                        line_parts.append(w_text)
                
                line_text = " ".join(line_parts)
                events.append(f"Dialogue: 0,{start_str},{end_str},Default,,0,0,0,,{line_text}")
                
        return header + "\n".join(events) + "\n"

    def _group_into_phrases(self, words: list[dict]) -> list[list[dict]]:
        """
        Groups the words list into phrases of 3-4 words.
        """
        n = len(words)
        if n == 0:
            return []
            
        # Get optimal sizes
        sizes = self._get_chunk_sizes(n)
        
        phrases = []
        idx = 0
        for size in sizes:
            phrases.append(words[idx : idx + size])
            idx += size
        return phrases

    def _get_chunk_sizes(self, n: int) -> list[int]:
        """
        Generates list of sizes for chunks of words, striving for 3-4 elements each.
        """
        if n <= 0:
            return []
        if n == 1:
            return [1]
        if n == 2:
            return [2]
        if n == 5:
            return [3, 2]
        
        for x in range(n // 4, -1, -1):
            rem = n - 4 * x
            if rem % 3 == 0:
                y = rem // 3
                return [4] * x + [3] * y
        return [n]  # Fallback

    def _format_timestamp(self, seconds: float) -> str:
        """
        Formats seconds into ASS timestamp format h:mm:ss.cs (centiseconds).
        """
        if seconds < 0:
            seconds = 0.0
        total_centiseconds = int(round(seconds * 100))
        h = total_centiseconds // 360000
        m = (total_centiseconds % 360000) // 6000
        s = (total_centiseconds % 6000) // 100
        cs = total_centiseconds % 100
        return f"{h}:{m:02d}:{s:02d}.{cs:02d}"

    def _generate_elevenlabs(
        self, text: str, voice_id: str, output_audio_path: str, output_ass_path: str,
        model_id: str, stability: float, similarity_boost: float, speed: float
    ) -> None:
        import requests
        import base64
        import json
        import re

        audio_dir = os.path.dirname(output_audio_path)
        if audio_dir:
            os.makedirs(audio_dir, exist_ok=True)
        ass_dir = os.path.dirname(output_ass_path)
        if ass_dir:
            os.makedirs(ass_dir, exist_ok=True)

        cleaned_text = re.sub(r'\.{2,}', ' ', text)
        cleaned_text = re.sub(r'\s+', ' ', cleaned_text).strip()

        url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}/stream/with-timestamps"
        headers = {
            "xi-api-key": self.elevenlabs_api_key or "",
            "Content-Type": "application/json"
        }
        payload = {
            "text": cleaned_text,
            "model_id": model_id,
            "voice_settings": {
                "stability": stability,
                "similarity_boost": similarity_boost,
                "speed": speed
            }
        }

        response = requests.post(url, json=payload, headers=headers, stream=True)
        if response.status_code != 200:
            raise RuntimeError(f"ElevenLabs TTS failed: {response.status_code} - {response.text}")

        audio_data = bytearray()
        characters = []
        start_times = []
        end_times = []

        for line in response.iter_lines():
            if line:
                chunk = json.loads(line)
                audio_b64 = chunk.get("audio_base64")
                if audio_b64:
                    audio_data.extend(base64.b64decode(audio_b64))
                
                alignment = chunk.get("alignment")
                if alignment:
                    characters.extend(alignment.get("characters", []))
                    start_times.extend(alignment.get("character_start_times_seconds", []))
                    end_times.extend(alignment.get("character_end_times_seconds", []))

        with open(output_audio_path, "wb") as f:
            f.write(audio_data)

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
                
        if current_word_chars:
            word_text = "".join(current_word_chars)
            words.append({
                "text": word_text,
                "start": current_word_start,
                "end": previous_char_end
            })

        ass_content = self._create_ass_content(words)
        with open(output_ass_path, "w", encoding="utf-8") as ass_file:
            ass_file.write(ass_content)
