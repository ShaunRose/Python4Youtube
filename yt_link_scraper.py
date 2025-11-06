# youtube_link_scraper.py

import requests
from bs4 import BeautifulSoup
import re

YOUTUBE_REGEX = r"(https?://(?:www\.)?(?:youtube\.com/watch\?v=|youtu\.be/)[\w\-]+)"

def extract_youtube_links_from_website(url):
    try:
        response = requests.get(url, verify=False)
        response.raise_for_status()
    except Exception as e:
        print(f"❌ Failed to fetch website: {e}")
        return []

    soup = BeautifulSoup(response.text, "html.parser")
    raw_links = [a.get("href") for a in soup.find_all("a", href=True)]
    
    youtube_links = set()
    for link in raw_links:
        matches = re.findall(YOUTUBE_REGEX, link)
        youtube_links.update(matches)
    
    return list(youtube_links)

if __name__ == "__main__":
    target_url = input("🌐 Enter website URL: ")
    links = extract_youtube_links_from_website(target_url)

    if links:
        joined = ", ".join(links)
        with open("youtube_links.txt", "w", encoding="utf-8") as f:
            f.write(joined)
        print(f"✅ Found {len(links)} YouTube links. Saved to youtube_links.txt")
    else:
        print("⚠️ No YouTube links found.")
