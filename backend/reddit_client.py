import os
import requests
from urllib.parse import urlparse

class RedditClient:
    """
    A client to interact with Reddit API anonymously and fetch/download media.
    """
    def __init__(self, user_agent: str = None):
        # Reddit guidelines request a unique, descriptive User-Agent
        self.user_agent = user_agent or "python:komik-video-otomasyonu:v1.0 (by /u/atila)"
        self.headers = {"User-Agent": self.user_agent}

    def fetch_posts(self, subreddit: str, limit: int = 10) -> list[dict]:
        """
        Fetch hot posts from a subreddit using the anonymous JSON API.
        Filters out text-only posts and returns a list of dictionaries with post metadata.
        """
        url = f"https://www.reddit.com/r/{subreddit}/hot.json"
        # Fetch slightly more posts than limit to ensure we satisfy the limit after filtering
        params = {"limit": max(limit * 2, 25)}
        
        try:
            response = requests.get(url, headers=self.headers, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
        except Exception as e:
            print(f"Error fetching posts from r/{subreddit}: {e}")
            return []
            
        posts = []
        children = data.get("data", {}).get("children", [])
        
        for child in children:
            post_data = child.get("data", {})
            if not post_data:
                continue
                
            # Filter out text-only posts (self posts / text posts)
            is_self = post_data.get("is_self", False)
            post_url = post_data.get("url", "")
            
            if is_self or not post_url:
                continue
                
            # Filter out comments links or self-reddit links that act as text posts
            if "reddit.com/r/" in post_url and "/comments/" in post_url:
                continue
                
            post_id = post_data.get("id")
            title = post_data.get("title")
            is_video = post_data.get("is_video", False)
            score = post_data.get("score", 0)
            over_18 = post_data.get("over_18", False)
            
            # Extract fallback URL for Reddit videos
            fallback_url = None
            if is_video:
                secure_media = post_data.get("secure_media")
                media = post_data.get("media")
                if secure_media and "reddit_video" in secure_media:
                    fallback_url = secure_media["reddit_video"].get("fallback_url")
                elif media and "reddit_video" in media:
                    fallback_url = media["reddit_video"].get("fallback_url")
            
            posts.append({
                "id": post_id,
                "title": title,
                "url": post_url,
                "is_video": is_video,
                "score": score,
                "over_18": over_18,
                "fallback_url": fallback_url
            })
            
            if len(posts) >= limit:
                break
                
        return posts

    def download_media(self, post: dict, download_dir: str) -> dict:
        """
        Download the image or video file of the post.
        For video posts, tries to download both video and audio tracks, returning their paths.
        """
        os.makedirs(download_dir, exist_ok=True)
        post_id = post.get("id")
        is_video = post.get("is_video", False)
        
        if is_video:
            video_url = post.get("fallback_url") or post.get("url")
            if not video_url:
                raise ValueError(f"No video URL found for post {post_id}")
                
            video_path = os.path.join(download_dir, f"{post_id}_video.mp4")
            
            # Download video track
            self._download_file(video_url, video_path)
            
            # Try to get audio track
            audio_path = None
            clean_video_url = video_url.split("?")[0]
            
            if "/" in clean_video_url:
                # Find the directory URL (everything up to the last slash)
                dir_url = clean_video_url.rsplit("/", 1)[0] + "/"
                video_filename = clean_video_url.rsplit("/", 1)[1]
                
                # Suffixes to check for audio
                audio_filenames = [
                    "DASH_AUDIO_128.mp4",
                    "DASH_audio.mp4",
                    "CMAF_AUDIO_128.mp4",
                    "CMAF_audio.mp4"
                ]
                
                # Prioritize based on what the video filename starts with (CMAF or DASH)
                if video_filename.startswith("CMAF_"):
                    audio_filenames = [
                        "CMAF_AUDIO_128.mp4",
                        "CMAF_audio.mp4",
                        "DASH_AUDIO_128.mp4",
                        "DASH_audio.mp4"
                    ]
                
                for audio_filename in audio_filenames:
                    # Make sure we don't try to download the video file itself as audio
                    if audio_filename == video_filename:
                        continue
                        
                    candidate_url = dir_url + audio_filename
                    
                    if self._check_url_exists(candidate_url):
                        temp_audio_path = os.path.join(download_dir, f"{post_id}_audio.mp4")
                        try:
                            self._download_file(candidate_url, temp_audio_path)
                            audio_path = temp_audio_path
                            break  # Successfully downloaded, stop testing other filenames
                        except Exception as e:
                            print(f"Failed to download audio from {candidate_url}: {e}")
                            
            return {
                "video_path": video_path,
                "audio_path": audio_path
            }
            
        else:
            url = post.get("url")
            if not url:
                raise ValueError(f"No URL found for post {post_id}")
                
            # Get extension from URL
            parsed_url = urlparse(url)
            path = parsed_url.path
            _, ext = os.path.splitext(path)
            
            # If no extension or a very long one, default to .jpg
            if not ext or len(ext) > 5:
                ext = ".jpg"
                
            image_path = os.path.join(download_dir, f"{post_id}{ext}")
            self._download_file(url, image_path)
            
            return {
                "image_path": image_path
            }

    def _download_file(self, url: str, dest_path: str):
        response = requests.get(url, headers=self.headers, stream=True, timeout=15)
        response.raise_for_status()
        with open(dest_path, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
                    
    def _check_url_exists(self, url: str) -> bool:
        try:
            # Using GET with stream=True is efficient and works with Reddit CDN
            response = requests.get(url, headers=self.headers, stream=True, timeout=5)
            return response.status_code == 200
        except Exception:
            return False
