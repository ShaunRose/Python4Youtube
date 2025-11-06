import yt_dlp

def download_video():
    url = input("Enter the video URL: ")

    options = {
        'format': 'best',  # downloads best quality video+audio
        'outtmpl': '%(title)s.%(ext)s',  # names file after the video title
    }

    with yt_dlp.YoutubeDL(options) as ydl:
        try:
            ydl.download([url])
            print("Download completed successfully.")
        except Exception as e:
            print(f"An error occurred: {e}")

if __name__ == "__main__":
    download_video()
