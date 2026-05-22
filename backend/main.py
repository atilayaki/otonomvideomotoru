import os
import sys
from typing import Optional, List, Dict, Any
from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from dotenv import load_dotenv

# Configure stdout and stderr to use UTF-8 to prevent encoding errors on Windows
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')

# Load environment variables
load_dotenv()

from reddit_client import RedditClient
from youtube_client import YouTubeClient
from tts_client import TTSClient
from gemini_client import GeminiClient
from video_processor import VideoProcessor

app = FastAPI(title="Komik Video Otomasyonu API")

# Configure CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Define directories
backend_dir = os.path.dirname(os.path.abspath(__file__))
temp_dir = os.path.join(backend_dir, "temp")
outputs_dir = os.path.join(backend_dir, "outputs")
music_dir = os.path.join(backend_dir, "music")

# Create directories
os.makedirs(temp_dir, exist_ok=True)
os.makedirs(outputs_dir, exist_ok=True)
os.makedirs(music_dir, exist_ok=True)

# Mount outputs as static files
app.mount("/outputs", StaticFiles(directory=outputs_dir), name="outputs")

# Instantiate clients
reddit_client = RedditClient()
youtube_client = YouTubeClient()
tts_client = TTSClient()
gemini_client = GeminiClient()
video_processor = VideoProcessor()

# Pydantic models
class ScriptRequest(BaseModel):
    id: str
    title: str
    url: str
    is_video: bool
    fallback_url: Optional[str] = None

def get_or_download_media(post: Any, post_temp_dir: str) -> str:
    """
    Downloads the post media if it does not already exist, and returns the path to the media.
    """
    # Check if media already downloaded
    if os.path.exists(post_temp_dir):
        for file in os.listdir(post_temp_dir):
            if post.is_video and file.endswith("_video.mp4"):
                media_path = os.path.join(post_temp_dir, file)
                if os.path.getsize(media_path) > 0:
                    return media_path
            elif not post.is_video and (file.startswith(post.id) and not file.endswith("_video.mp4") and not file.endswith("_audio.mp4") and not file.endswith("voice.mp3") and not file.endswith("subs.ass")):
                media_path = os.path.join(post_temp_dir, file)
                if os.path.getsize(media_path) > 0:
                    return media_path

    # Not found, download it
    post_dict = post.dict()
    if post.id.startswith("yt_") or post.id.startswith("custom_"):
        downloaded = youtube_client.download_media(post_dict, post_temp_dir)
    else:
        downloaded = reddit_client.download_media(post_dict, post_temp_dir)

    if post.is_video:
        media_path = downloaded.get("video_path")
    else:
        media_path = downloaded.get("image_path")

    return media_path

class PostModel(BaseModel):
    id: str
    title: str
    url: str
    is_video: bool
    fallback_url: Optional[str] = None

class RenderRequest(BaseModel):
    post: PostModel
    script: str
    voice: str
    rate: str = "+20%"
    bg_music: Optional[str] = None
    bg_music_volume: float = 0.15
    eleven_model: Optional[str] = "eleven_multilingual_v2"
    stability: Optional[float] = 0.5
    similarity_boost: Optional[float] = 0.75
    speed: Optional[float] = None


@app.get("/api/posts", response_model=List[Dict[str, Any]])
def get_posts(subreddit: str = Query("memes"), limit: int = Query(10), platform: str = Query("reddit")):
    """
    Fetch posts from Reddit or YouTube.
    """
    try:
        if platform == "youtube":
            posts = youtube_client.fetch_posts(query=subreddit, limit=limit)
        else:
            posts = reddit_client.fetch_posts(subreddit=subreddit, limit=limit)
        return posts
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch posts: {str(e)}")

@app.get("/api/post-info", response_model=Dict[str, Any])
def get_post_info(url: str = Query(...)):
    """
    Fetch metadata/title for a custom URL using YouTubeClient.
    """
    try:
        post = youtube_client.fetch_custom_url_info(url)
        return post
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch video info: {str(e)}")

@app.get("/api/voices", response_model=List[Dict[str, str]])
def get_voices():
    """
    Get list of available TTS voices.
    """
    try:
        return tts_client.list_voices()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch voices: {str(e)}")

@app.get("/api/music", response_model=List[str])
def get_music():
    """
    Scan music/ directory for .mp3 files and return their names.
    """
    try:
        if not os.path.exists(music_dir):
            return []
        
        music_files = []
        for file in os.listdir(music_dir):
            if file.lower().endswith(".mp3"):
                music_files.append(file)
        
        return sorted(music_files)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to scan music directory: {str(e)}")

@app.post("/api/generate-script")
def generate_script(request: ScriptRequest):
    """
    Generate script from post title and visual analysis using GeminiClient.
    """
    try:
        post_temp_dir = os.path.join(temp_dir, request.id)
        os.makedirs(post_temp_dir, exist_ok=True)
        
        # Download media to inspect it
        try:
            media_path = get_or_download_media(request, post_temp_dir)
        except Exception as download_err:
            print(f"Download failed during script generation, using fallback title-only: {download_err}")
            media_path = None
            
        # Determine duration if it's a video
        duration = None
        if request.is_video and media_path and os.path.exists(media_path):
            try:
                duration = video_processor.get_duration(media_path)
            except Exception as e:
                print(f"Error getting video duration: {e}")
                
        script = gemini_client.generate_script(
            post_title=request.title,
            media_path=media_path,
            is_video=request.is_video,
            duration=duration
        )
        return {"script": script}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate script: {str(e)}")

@app.post("/api/render")
def render_video(request: RenderRequest, api_request: Request):
    """
    Render video by downloading media, generating speech + subtitles, and combining using FFmpeg.
    """
    post_id = request.post.id
    post_temp_dir = os.path.join(temp_dir, post_id)
    
    try:
        # Create a temp directory for this post
        os.makedirs(post_temp_dir, exist_ok=True)
        
        # a. Download media (reuses helper to avoid double download)
        media_path = get_or_download_media(request.post, post_temp_dir)
            
        if not media_path or not os.path.exists(media_path):
            raise ValueError("Failed to download media file.")
            
        # b. Generate speech audio and ASS subtitles
        voice_path = os.path.join(post_temp_dir, "voice.mp3")
        subs_path = os.path.join(post_temp_dir, "subs.ass")
        
        tts_client.generate_audio_and_subtitles(
            text=request.script,
            voice=request.voice,
            output_audio_path=voice_path,
            output_ass_path=subs_path,
            rate=request.rate,
            model_id=request.eleven_model,
            stability=request.stability,
            similarity_boost=request.similarity_boost,
            speed=request.speed
        )
        
        # c. Resolve background music path if selected
        bg_music_path = None
        if request.bg_music:
            bg_music_path = os.path.join(music_dir, request.bg_music)
            if not os.path.exists(bg_music_path):
                raise ValueError(f"Background music file '{request.bg_music}' not found in music directory.")
        
        # d. Compile video using VideoProcessor
        output_video_path = os.path.join(outputs_dir, f"{post_id}_final.mp4")
        
        success = video_processor.generate_video(
            media_path=media_path,
            is_video=request.post.is_video,
            tts_audio_path=voice_path,
            subtitle_path=subs_path,
            output_path=output_video_path,
            bg_music_path=bg_music_path,
            bg_music_volume=request.bg_music_volume
        )
        
        if not success or not os.path.exists(output_video_path):
            raise RuntimeError("FFmpeg processing failed to generate final video.")
            
        base_url = str(api_request.base_url).rstrip("/")
        video_url = f"{base_url}/outputs/{post_id}_final.mp4"
        return {
            "success": True,
            "video_url": video_url,
            "error": None
        }
        
    except Exception as e:
        return {
            "success": False,
            "video_url": None,
            "error": str(e)
        }

# Mount frontend dist folder if it exists (must be mounted at the very end to avoid capturing API routes)
frontend_dist_dir = os.path.join(os.path.dirname(backend_dir), "frontend", "dist")
if os.path.exists(frontend_dist_dir):
    app.mount("/", StaticFiles(directory=frontend_dist_dir, html=True), name="frontend")

