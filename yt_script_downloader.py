import json
import re
import time
import random
from urllib.parse import urlparse, parse_qs
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import TranscriptsDisabled, NoTranscriptFound
from yt_dlp import YoutubeDL
from requests.exceptions import HTTPError

OUTPUT_FILE = "all_transcripts.json"
BASE_DELAY = 10  # seconds
MAX_RETRIES = 5
MAX_TOTAL_WAIT = 120  # Max total wait per video in seconds before giving up

def sanitize_filename(name):
    return re.sub(r'[\\/*?:"<>|]', "", name)

def get_video_id(url):
    query = urlparse(url)
    if query.hostname == 'youtu.be':
        return query.path[1:]
    elif query.hostname in ['www.youtube.com', 'youtube.com']:
        if query.path == '/watch':
            return parse_qs(query.query)['v'][0]
        elif query.path.startswith('/embed/'):
            return query.path.split('/')[2]
    raise ValueError("Invalid YouTube URL")

def get_video_title(video_url):
    with YoutubeDL({'quiet': True}) as ydl:
        info = ydl.extract_info(video_url, download=False)
        return sanitize_filename(info.get("title", "video"))

def get_transcript_data(video_url):
    video_id = get_video_id(video_url)
    title = get_video_title(video_url)
    print(f"⏳ Fetching transcript for: {title}")

    total_waited = 0
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            transcript = YouTubeTranscriptApi.get_transcript(video_id)
            transcript_text = "\n".join([entry['text'] for entry in transcript])
            print(f"✅ Fetched transcript for: {title}")
            return {
                "title": title,
                "transcript": transcript_text
            }
        except TranscriptsDisabled:
            print(f"❌ Transcripts are disabled for: {video_url}")
            return None
        except NoTranscriptFound:
            print(f"❌ No transcript found for: {video_url}")
            return None
        except Exception as e:
            err_str = str(e)
            if '429' in err_str or 'Too Many Requests' in err_str:
                if attempt == MAX_RETRIES or total_waited >= MAX_TOTAL_WAIT:
                    print(f"❌ Max retries or max wait time reached for {video_url}")
                    print(f"❌ Error: {e}")
                    return None
                delay = BASE_DELAY * (2 ** (attempt - 1)) + random.uniform(0, 5)
                total_waited += delay
                print(f"⚠️ 429 Too Many Requests. Retry {attempt}/{MAX_RETRIES} in {int(delay)}s... (total waited {int(total_waited)}s)")
                time.sleep(delay)
            else:
                print(f"❌ Error for {video_url}: {e}")
                return None

if __name__ == "__main__":
    urls = input("Enter YouTube URLs (comma separated): ").split(',')

    try:
        with open(OUTPUT_FILE, "r", encoding="utf-8") as f:
            transcripts = json.load(f)
            existing_titles = {item["title"] for item in transcripts}
    except FileNotFoundError:
        transcripts = []
        existing_titles = set()

    total = len(urls)
    for i, url in enumerate(urls, 1):
        url = url.strip()
        try:
            title = get_video_title(url)
        except Exception:
            print(f"⚠️ Skipping invalid or inaccessible URL: {url}")
            continue

        if title in existing_titles:
            print(f"🔁 Already processed: {title}")
            continue

        print(f"📄 [{i}/{total}] ({int((i/total)*100)}%) Processing: {title}")
        data = get_transcript_data(url)
        if data:
            transcripts.append(data)
            existing_titles.add(data["title"])

            # Save progress after each successful fetch
            with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
                json.dump(transcripts, f, ensure_ascii=False, indent=2)

            # Delay between each request regardless of success or fail to reduce rate limit hits
            sleep_time = BASE_DELAY + random.uniform(0, 5)
            print(f"⏳ Waiting {int(sleep_time)} seconds before next request...")
            time.sleep(sleep_time)

    if transcripts:
        print(f"📁 All transcripts saved to {OUTPUT_FILE}")
    else:
        print("⚠️ No transcripts were saved.")
