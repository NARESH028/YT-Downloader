# url = "https://youtu.be/i68kdMPufE0"



import streamlit as st
import yt_dlp
import os
from pathlib import Path
import shutil
import subprocess

deno_path = shutil.which("deno")

if deno_path:
    result = subprocess.run(
        [deno_path, "--version"],
        capture_output=True,
        text=True
    )
    st.write("Deno version:", result.stdout)


# -------------------------------
# PAGE CONFIGURATION
# -------------------------------

st.set_page_config(
    page_title="YouTube Downloader",
    page_icon="🎬",
    layout="centered"
)
st.write("Deno path:", shutil.which("deno"))
st.write("yt-dlp version:", yt_dlp.version.__version__)

st.title("🎬 YouTube Video Downloader - Naresh kumar")
st.write("Download videos in MP4 and audio in MP3 format.")


# -------------------------------
# DOWNLOAD DIRECTORY
# -------------------------------

DOWNLOAD_DIR = Path.home() / "Downloads" / "YT Downloader"
DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)


# -------------------------------
# PROGRESS TRACKING
# -------------------------------

progress_bar = st.progress(0)
status_text = st.empty()


def progress_hook(d):

    if d["status"] == "downloading":

        total = d.get("total_bytes") or d.get("total_bytes_estimate")
        downloaded = d.get("downloaded_bytes", 0)

        if total:
            percent = int(downloaded / total * 100)

            progress_bar.progress(min(percent, 100))
            status_text.write(f"Downloading... {percent}%")

    elif d["status"] == "finished":

        status_text.write("Download completed. Processing file...")


# -------------------------------
# DOWNLOAD VIDEO FUNCTION
# -------------------------------

def download_video(url):

    video_options = {
        "format": "bestvideo+bestaudio/best",
        "merge_output_format": "mp4",
        "outtmpl": str(
            DOWNLOAD_DIR / "%(title).150B [%(id)s].%(ext)s"
        ),
        "progress_hooks": [progress_hook],
        "noplaylist": True,
        "quiet": False,
        "verbose": True,
        "js_runtimes": {
            "deno": {}
        }
    }

    with yt_dlp.YoutubeDL(video_options) as ydl:
        ydl.download([url])


# -------------------------------
# DOWNLOAD AUDIO FUNCTION
# -------------------------------

def download_audio(url):

    audio_options = {
        "format": "bestaudio/best",
        "outtmpl": str(
            DOWNLOAD_DIR / "%(title).150B [%(id)s].%(ext)s"
        ),
        "progress_hooks": [progress_hook],
        "noplaylist": True,
        "quiet": True,
        "js_runtimes": {
            "deno": {}
        },
        "postprocessors": [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            "preferredquality": "192"
        }]
    }

    with yt_dlp.YoutubeDL(audio_options) as ydl:
        ydl.download([url])


# -------------------------------
# USER INTERFACE
# -------------------------------

video_url = st.text_input(
    "Enter YouTube Video URL",
    placeholder="https://www.youtube.com/watch?v=..."
)

download_type = st.selectbox(
    "What would you like to download?",
    [
        "Both Video and Audio",
        "Only Video (MP4)",
        "Only Audio (MP3)"
    ]
)


# -------------------------------
# START DOWNLOAD
# -------------------------------

if st.button("Start Download", type="primary"):

    if not video_url.strip():

        st.error("Please enter a YouTube video URL.")

    elif "youtube.com" not in video_url and "youtu.be" not in video_url:

        st.error("Please enter a valid YouTube URL.")

    else:

        try:

            with st.spinner("Fetching video information..."):

                info_options = {
                    "quiet": True,
                    "noplaylist": True,
                    "js_runtimes": {
                        "deno": {}
                    }
                }

                with yt_dlp.YoutubeDL(info_options) as ydl:

                    info = ydl.extract_info(
                        video_url,
                        download=False
                    )

            st.subheader(info.get("title", "YouTube Video"))

            thumbnail = info.get("thumbnail")

            if thumbnail:
                st.image(thumbnail, width=400)


            # -------------------------------
            # ONLY VIDEO
            # -------------------------------

            if download_type == "Only Video (MP4)":

                st.subheader("Downloading Video")
                progress_bar.progress(0)

                download_video(video_url)

                st.success("Video downloaded successfully!")


            # -------------------------------
            # ONLY AUDIO
            # -------------------------------

            elif download_type == "Only Audio (MP3)":

                st.subheader("Downloading Audio")
                progress_bar.progress(0)

                download_audio(video_url)

                st.success("Audio downloaded successfully!")


            # -------------------------------
            # BOTH VIDEO AND AUDIO
            # -------------------------------

            else:

                st.subheader("Downloading Video + Audio")

                progress_bar.progress(0)
                download_video(video_url)

                st.success("Video downloaded successfully!")

                progress_bar.progress(0)
                download_audio(video_url)

                st.success("Audio downloaded successfully!")


            # -------------------------------
            # DOWNLOAD COMPLETED
            # -------------------------------

            progress_bar.progress(100)

            status_text.success("Download completed!")

            st.info(
                f"Files saved in: {DOWNLOAD_DIR}"
            )

        except Exception as e:

            st.error(f"Download failed: {str(e)}")


# -------------------------------
# FOOTER
# -------------------------------

st.divider()

st.caption("Built with Python, Streamlit and yt-dlp")
