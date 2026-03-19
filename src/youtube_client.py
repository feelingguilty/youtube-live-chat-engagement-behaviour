import yt_dlp
from youtube_transcript_api import YouTubeTranscriptApi, TranscriptsDisabled, NoTranscriptFound
import re

class YouTubeClient:
    def __init__(self, url: str):
        self.url = url
        self.video_id = self._extract_video_id(url)
        if not self.video_id:
            raise ValueError(f"Could not extract video ID from URL: {url}")

    def _extract_video_id(self, url: str) -> str:
        """Extracts the YouTube video ID from various URL formats."""
        patterns = [
            r'(?:v=|\/)([0-9A-Za-z_-]{11}).*',
            r'(?:embed\/|v\/|youtu.be\/|v=)([0-9A-Za-z_-]{11})',
            r'(?:watch\?v=)([0-9A-Za-z_-]{11})'
        ]
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        return ""

    def get_metadata(self) -> dict:
        """Fetches video metadata using yt-dlp."""
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'skip_download': True,
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(self.url, download=False)
            return {
                "title": info.get("title"),
                "is_live": info.get("is_live", False),
                "duration": info.get("duration"),
                "uploader": info.get("uploader"),
            }

    def get_transcript(self, languages=['en','hi']) -> list[dict]:
        """Fetches the transcript for the video."""
        try:
            result = YouTubeTranscriptApi.get_transcript(self.video_id, languages=languages)
            logging.info(f"Transcript fetched successfully: {result}")
            return result
        except (TranscriptsDisabled, NoTranscriptFound) as e:
            # Try to get list of available transcripts
            try:
                transcript_list = YouTubeTranscriptApi.list_transcripts(self.video_id)
                # Just get the first available transcript if 'en' is not found
                for transcript in transcript_list:
                    return transcript.fetch()
            except Exception:
                raise ValueError(f"Transcript not found for video: {self.video_id}") from e
        except Exception as e:
            raise ValueError(f"Error fetching transcript: {str(e)}") from e
