import subprocess
import re
from pathlib import Path


def validate_youtube_url(url: str) -> bool:
    """Validate if the URL is a valid YouTube URL"""
    # Check if it's a YouTube domain
    youtube_domains = ['youtube.com', 'youtu.be', 'youtube-nocookie.com', 'www.youtube.com', 'www.youtu.be']
    
    # Simple check: contains youtube domain and has video ID parameter
    is_youtube = any(domain in url.lower() for domain in youtube_domains)
    
    if not is_youtube:
        return False
    
    # Check for video ID (11 characters) in various formats
    # Handles: watch?v=ID, youtu.be/ID, embed/ID, v/ID, or v=ID anywhere in URL
    video_id_patterns = [
        r'[?&]v=([a-zA-Z0-9_-]{11})',  # ?v= or &v=
        r'youtu\.be/([a-zA-Z0-9_-]{11})',  # youtu.be/ID
        r'embed/([a-zA-Z0-9_-]{11})',  # embed/ID
        r'/v/([a-zA-Z0-9_-]{11})',  # /v/ID
    ]
    
    for pattern in video_id_patterns:
        if re.search(pattern, url):
            return True
    
    return False


def download_audio(url: str, out_dir: str) -> str:
    """
    Download audio from YouTube video using yt-dlp
    
    Args:
        url: YouTube video URL
        out_dir: Output directory for downloaded audio
        
    Returns:
        Path to the downloaded audio file
        
    Raises:
        ValueError: If URL is invalid
        RuntimeError: If download fails
    """
    # Validate URL
    if not validate_youtube_url(url):
        raise ValueError(f"Invalid YouTube URL: {url}")
    
    # Create output directory
    out_dir = Path(out_dir)
    out_dir.mkdir(exist_ok=True, parents=True)
    
    output_template = str(out_dir / "%(id)s.%(ext)s")
    
    # Try to download without FFmpeg conversion first
    # Download best audio in original format (no conversion needed)
    cmd = [
        "yt-dlp",
        "-f", "bestaudio[ext=m4a]/bestaudio[ext=webm]/bestaudio",
        "-o", output_template,
        "--no-playlist",  # Only download single video
        "--quiet",  # Less verbose output
        "--progress",  # Show progress bar
        url,
    ]
    
    try:
        subprocess.check_call(cmd)
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"Failed to download audio from YouTube: {e}")
    except FileNotFoundError:
        raise RuntimeError(
            "yt-dlp not found. Please install it: pip install yt-dlp"
        )
    
    # Find the downloaded audio file (any format)
    audio_files = list(out_dir.glob("*.*"))
    # Filter out non-audio files
    audio_extensions = ['.m4a', '.webm', '.opus', '.mp3', '.wav', '.ogg']
    audio_files = [f for f in audio_files if f.suffix.lower() in audio_extensions]
    
    if not audio_files:
        raise RuntimeError("Audio download failed - no audio file found.")
    
    return str(audio_files[0])

