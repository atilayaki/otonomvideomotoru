import sys
import os

# Configure stdout and stderr to use UTF-8 to prevent encoding errors on Windows
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_get_posts():
    print("Testing GET /api/posts...")
    # Fetch posts with default query parameters
    response = client.get("/api/posts")
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    
    posts = response.json()
    assert isinstance(posts, list), "Response should be a list"
    print(f"GET /api/posts returned {len(posts)} posts.")
    
    if len(posts) > 0:
        post = posts[0]
        # Check required keys in returned post dictionaries
        for key in ["id", "title", "url", "is_video", "score", "over_18", "fallback_url"]:
            assert key in post, f"Key '{key}' missing from post"
        print("Post structure verification passed.")

def test_get_voices():
    print("Testing GET /api/voices...")
    response = client.get("/api/voices")
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    
    voices = response.json()
    assert isinstance(voices, list), "Response should be a list"
    assert len(voices) > 0, "Voices list should not be empty"
    
    for voice in voices:
        assert "id" in voice, "Voice missing 'id'"
        assert "name" in voice, "Voice missing 'name'"
    print(f"GET /api/voices returned {len(voices)} voices.")

def test_get_music():
    print("Testing GET /api/music...")
    response = client.get("/api/music")
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    
    music = response.json()
    assert isinstance(music, list), "Response should be a list of music files"
    print(f"GET /api/music returned {len(music)} music files: {music}")

def test_generate_script():
    print("Testing POST /api/generate-script...")
    payload = {
        "id": "test_id_123",
        "title": "My hilarious code finally worked on the first try!",
        "url": "https://example.com/nonexistent_image.jpg",
        "is_video": False,
        "fallback_url": None
    }
    response = client.post("/api/generate-script", json=payload)
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    
    data = response.json()
    assert "script" in data, "Response should contain 'script' key"
    assert isinstance(data["script"], str), "Script should be a string"
    assert len(data["script"]) > 0, "Script should not be empty"
    print("POST /api/generate-script returned script successfully.")
    print(f"Generated script: {data['script']}")

def test_get_post_info():
    print("Testing GET /api/post-info...")
    url = "https://www.youtube.com/watch?v=BQOzdbqP1d4"
    response = client.get(f"/api/post-info?url={url}")
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    
    post = response.json()
    assert isinstance(post, dict), "Response should be a dictionary"
    assert post["id"] == "custom_BQOzdbqP1d4", f"Expected custom_BQOzdbqP1d4, got {post['id']}"
    assert "title" in post, "Response missing 'title'"
    assert post["url"] == url, "Response URL mismatch"
    print("GET /api/post-info passed successfully.")

if __name__ == "__main__":
    print("Running FastAPI app integration tests...")
    try:
        test_get_posts()
        test_get_voices()
        test_get_music()
        test_generate_script()
        test_get_post_info()
        print("\nALL TESTS PASSED SUCCESSFULLY!")
        sys.exit(0)
    except AssertionError as e:
        print(f"\nTEST FAILURE: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\nUNEXPECTED ERROR: {e}")
        sys.exit(1)
