import os
import yt_dlp

class YouTubeClient:
    """
    A client to search and download YouTube videos/shorts using yt-dlp.
    """
    def __init__(self):
        pass

    def fetch_posts(self, query: str, limit: int = 10) -> list[dict]:
        """
        Search YouTube for videos/shorts matching the query and return them as posts.
        """
        if not query or not query.strip():
            query = "funny memes shorts"
            
        search_query = f"ytsearch{limit}:{query}"
        
        ydl_opts = {
            'quiet': True,
            'extract_flat': 'in_playlist',
            'skip_download': True,
        }
        
        posts = []
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                result = ydl.extract_info(search_query, download=False)
                entries = result.get('entries', [])
                for entry in entries:
                    if not entry:
                        continue
                    video_id = entry.get('id')
                    title = entry.get('title')
                    url = entry.get('url') or f"https://www.youtube.com/watch?v={video_id}"
                    
                    posts.append({
                        "id": f"yt_{video_id}",
                        "title": title,
                        "url": url,
                        "is_video": True,
                        "score": 0,
                        "over_18": False,
                        "fallback_url": url
                    })
        except Exception as e:
            print(f"Error fetching YouTube videos for query '{query}': {e}")
            
        return posts

    def download_media(self, post: dict, download_dir: str) -> dict:
        """
        Download the video file using yt-dlp from YouTube or any other supported URL.
        """
        os.makedirs(download_dir, exist_ok=True)
        post_id = post.get("id")
        
        # Strip prefixes
        for prefix in ["yt_", "custom_"]:
            if post_id.startswith(prefix):
                post_id = post_id[len(prefix):]
                break
                
        url = post.get("url")
        video_path = os.path.join(download_dir, f"{post_id}_video.mp4")
        
        # Download best mp4 format or general best format and merge into mp4
        ydl_opts = {
            'outtmpl': video_path,
            'format': 'bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]/best[height<=720]/best',
            'merge_output_format': 'mp4',
            'quiet': True,
            'no_warnings': True,
        }
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
        except Exception as e:
            print(f"Error downloading video {url}: {e}")
            raise
            
        return {
            "video_path": video_path
        }

    def fetch_custom_url_info(self, url: str) -> dict:
        """
        Fetch title and metadata for any custom video URL supported by yt-dlp.
        """
        ydl_opts = {
            'quiet': True,
            'skip_download': True,
            'no_warnings': True,
        }
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                title = info.get('title') or "Özel Video"
                video_id = info.get('id') or str(abs(hash(url)))
                
                return {
                    "id": f"custom_{video_id}",
                    "title": title,
                    "url": url,
                    "is_video": True,
                    "score": info.get('view_count', 0),
                    "over_18": False,
                    "fallback_url": url
                }
        except Exception as e:
            print(f"Error fetching metadata for URL '{url}': {e}")
            # Fallback in case of extraction failure
            import hashlib
            url_hash = hashlib.md5(url.encode('utf-8')).hexdigest()[:10]
            return {
                "id": f"custom_{url_hash}",
                "title": "Özel Linkten Video",
                "url": url,
                "is_video": True,
                "score": 0,
                "over_18": False,
                "fallback_url": url
            }
