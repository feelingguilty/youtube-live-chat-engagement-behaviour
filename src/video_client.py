import subprocess
import os

class VideoClient:
    def __init__(self, url: str):
        self.url = url
        self.m3u8_url = None

    def get_stream_url(self):
        """Extracts the raw stream URLs (video/audio)."""
        try:
            print(f"📡 Extracting stream URLs for: {self.url}...")
            # Use 'best' to try and get a single stream if possible
            command = [
                "yt-dlp", "--no-playlist", "--quiet", "--no-warnings",
                "-f", "bestvideo[height<=720]+bestaudio/best",
                "-g", self.url
            ]
            self.stream_urls = subprocess.check_output(command, text=True).strip().split('\n')
            print(f"✅ Stream URLs extracted successfully ({len(self.stream_urls)} found).")
            return self.stream_urls
        except Exception as e:
            print(f"❌ Error extracting stream URL: {e}")
            try:
                print("🔄 Retrying with 'best' format for a single m3u8...")
                command = ["yt-dlp", "--no-playlist", "--quiet", "-f", "best", "-g", self.url]
                self.stream_urls = subprocess.check_output(command, text=True).strip().split('\n')
                return self.stream_urls
            except Exception as e2:
                print(f"❌ Persistent error extracting stream: {e2}")
                return None

    def capture_chunk(self, duration: int, output_filename: str):
        """Captures a video chunk (including audio)."""
        if not hasattr(self, 'stream_urls') or not self.stream_urls:
            self.get_stream_url()
        
        if not self.stream_urls:
            return None

        print(f"🎥 Capturing {duration}s video chunk to {output_filename}...")
        
        # Build ffmpeg command with possibly multiple inputs
        command = ["ffmpeg", "-y"]
        for url in self.stream_urls:
            command.extend(["-i", url])
        
        command.extend([
            "-t", str(duration),
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "28",
            "-c:a", "aac", "-b:a", "128k",
            "-s", "640x360", # Downscale for faster processing
            output_filename
        ])
        
        subprocess.run(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return output_filename
