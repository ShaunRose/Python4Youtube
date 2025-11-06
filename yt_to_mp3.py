import yt_dlp
import os
import re

def sanitize_filename(name):
    # Remove characters that are invalid in folder/file names
    return re.sub(r'[\\/*?:"<>|]', '', name)

def main():
    try:
        terminal_width = os.get_terminal_size().columns
        print("=" * terminal_width)
    except OSError:
        print("=" * 80)  # Fallback width if terminal size cannot be determined

    url = input("Enter the YouTube URL: ")
    print(f"🎯 URL received: {url}")

    # Step 1: Extract metadata with verbose output
    print("🔍 Extracting video metadata (verbose mode)...")
    ydl_opts_info = {
        'verbose': True,
        'nocheckcertificate': True,
        'ignore_playlist': True
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts_info) as ydl:
            info = ydl.extract_info(url, download=False)
            artist = info.get('artist') or info.get('uploader') or 'Unknown Artist'
            title = info.get('title', 'Unknown Title')
            print(f"✅ Metadata extracted: Title = {title}, Artist = {artist}")
    except Exception as e:
        print(f"❌ Failed to extract info: {e}")
        return

    artist_dir = sanitize_filename(artist)
    print(f"📁 Preparing directory: ./{artist_dir}")
    os.makedirs(artist_dir, exist_ok=True)

    # Step 2: Set up yt-dlp options for download
    print("⚙️ Setting up download options...")
    ydl_opts_download = {
        'format': 'bestaudio/best',
        'outtmpl': f'{artist_dir}/%(title)s.%(ext)s',
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
        'progress_hooks': [
            lambda d: print(f"📦 Download status: {d.get('_percent_str', '').strip()} {d['status']}")
            if d['status'] in ['downloading', 'finished'] else None
        ],
        'nocheckcertificate': True
    }

    # Step 3: Download into the artist's folder
    print("⬇️ Starting download...")
    try:
        with yt_dlp.YoutubeDL(ydl_opts_download) as ydl:
            ydl.download([url])
            print(f"✅ Download complete! Saved to ./{artist_dir}/")
    except Exception as e:
        print(f"❌ Download failed: {e}")

if __name__ == "__main__":
    main()
