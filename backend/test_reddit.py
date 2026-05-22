import os
import sys
from reddit_client import RedditClient

# Configure stdout and stderr to use UTF-8 to prevent encoding errors on Windows
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')


def test_reddit_client():
    client = RedditClient()
    subreddit = "funny"
    limit = 20
    
    print(f"Fetching hot posts from r/{subreddit}...")
    posts = client.fetch_posts(subreddit, limit=limit)
    print(f"Fetched {len(posts)} posts:")
    
    for i, post in enumerate(posts):
        print(f"\n[{i+1}] Title: {post['title']}")
        print(f"    ID: {post['id']}")
        print(f"    URL: {post['url']}")
        print(f"    Is Video: {post['is_video']}")
        print(f"    Score: {post['score']}")
        print(f"    Over 18: {post['over_18']}")
        if post['is_video']:
            print(f"    Fallback URL: {post['fallback_url']}")
            
    if not posts:
        print("No posts fetched. Cannot test download.")
        return
        
    # Download directory
    download_dir = os.path.join(os.path.dirname(__file__), "test_downloads")
    
    # Try to find one image post and one video post
    image_post = None
    video_post = None
    
    for post in posts:
        if post['is_video'] and not video_post:
            video_post = post
        elif not post['is_video'] and not image_post:
            # Simple check to make sure it's a direct image URL or standard host
            url = post['url'].lower()
            if any(url.endswith(ext) for ext in ['.jpg', '.jpeg', '.png', '.gif']) or 'i.redd.it' in url or 'i.imgur.com' in url:
                image_post = post
                
    posts_to_test = []
    if image_post:
        posts_to_test.append(("Image", image_post))
    if video_post:
        posts_to_test.append(("Video", video_post))
        
    # If we didn't find specific ones, just fallback to the first post
    if not posts_to_test:
        posts_to_test.append(("First Fetched", posts[0]))
        
    for label, target_post in posts_to_test:
        print(f"\n--- Testing {label} Download for Post ID: {target_post['id']} ---")
        print(f"URL: {target_post['url']}")
        try:
            paths = client.download_media(target_post, download_dir)
            print("Download successful!")
            print("Resulting paths:")
            for k, v in paths.items():
                print(f"  {k}: {v}")
                if v and os.path.exists(v):
                    print(f"    File exists and size is {os.path.getsize(v)} bytes.")
                else:
                    print("    File does not exist or path is None.")
        except Exception as e:
            print(f"Download failed: {e}")

if __name__ == "__main__":
    test_reddit_client()
