from src.video_client import VideoClient
from src.chat_client import ChatClient
from src.groq_client import GroqClient
from src.archive_manager import ArchiveManager
from src.clip_generator import ClipGenerator
import time
import os
import cv2
import subprocess

class VideoProcessor:
    def __init__(self, youtube_url: str, chunk_duration: int = 30):
        self.youtube_url = youtube_url
        self.chunk_duration = chunk_duration
        self.video_client = VideoClient(youtube_url)
        self.groq_client = GroqClient()
        self.archive_manager = ArchiveManager()
        self.clip_generator = ClipGenerator()
        
        # Extract video ID for chat
        from src.youtube_client import YouTubeClient
        temp_yt = YouTubeClient(youtube_url)
        self.chat_client = ChatClient(temp_yt.video_id)

    def start_agent(self, progress_callback=None):
        """Starts the real-time agent loop with Groq pipeline."""
        print("🚀 Initializing Real-Time Groq Multi-Modal Agent...")
        self.chat_client.start()
        
        stream_url = self.video_client.get_stream_url()
        if not stream_url:
            print("❌ Failed to get stream URL.")
            return

        previous_summary = "Stream just started."
        chunk_count = 0

        try:
            while True:
                chunk_count += 1
                output_video = f"chunk_{chunk_count}.mp4"
                output_audio = f"chunk_{chunk_count}.mp3"
                output_frame = f"frame_{chunk_count}.jpg"
                
                # 1. Capture Video Chunk
                self.video_client.capture_chunk(self.chunk_duration, output_video)
                
                if not os.path.exists(output_video):
                    print("⚠️ Video capture failed.")
                    continue

                # 2. Extract Audio and Frame
                self._extract_audio(output_video, output_audio)
                self._extract_key_frame(output_video, output_frame)
                
                # 3. Get Chat context
                chat_context = self.chat_client.get_recent_chat(self.chunk_duration)
                
                # 4. Groq Pipeline
                try:
                    print(f"🧠 Groq is analyzing segment {chunk_count}...")
                    # A. Transcribe Audio
                    transcript = self.groq_client.transcribe_audio(output_audio)
                    print(f"🎤 Transcription complete.")
                    
                    # B. Describe Frame
                    visual_desc = self.groq_client.describe_image(output_frame)
                    print(f"👁️ Visual analysis complete.")
                    
                    # C. Synthesize
                    analysis = self.groq_client.analyze_multimodal_data(
                        transcript, visual_desc, chat_context, previous_summary
                    )
                    print(f"⚡ Synthesis complete.")
                except Exception as e:
                    print(f"⚠️ Groq Pipeline error: {e}")
                    continue

                # 5. Archive and Handle Highlights
                self.archive_manager.add_segment(analysis, chat_context)
                
                if analysis.get("is_highlight"):
                    print(f"🚨 HIGHLIGHT DETECTED: {analysis.get('highlight_reason')}")
                    self.clip_generator.generate_clip(
                        output_video, self.chunk_duration, analysis.get("highlight_reason")
                    )

                # 6. Update context and report
                previous_summary = analysis.get("summary", previous_summary)
                
                if progress_callback:
                    progress_callback(analysis)
                else:
                    self._default_report(analysis, transcript)

                # Cleanup
                for f in [output_video, output_audio, output_frame]:
                    if os.path.exists(f): os.remove(f)

        except KeyboardInterrupt:
            print("\n🛑 Agent stopping...")
        finally:
            self.chat_client.stop()

    def _extract_audio(self, video_path: str, audio_path: str):
        """Extracts audio from a video file using FFmpeg."""
        print(f"🎵 Extracting audio from {video_path}...")
        # Use a more robust command that doesn't fail if map is tricky
        command = [
            "ffmpeg", "-y", "-i", video_path,
            "-vn", "-q:a", "0", audio_path
        ]
        result = subprocess.run(command, capture_output=True, text=True)
        
        if not os.path.exists(audio_path) or os.path.getsize(audio_path) < 100:
            print(f"⚠️ Audio extraction failed or produced empty file. FFmpeg says: {result.stderr}")
            # Fallback: try converting to wav
            if not os.path.exists(audio_path):
                print("🔄 Retrying audio extraction in WAV format...")
                command_wav = [
                    "ffmpeg", "-y", "-i", video_path,
                    "-vn", "-acodec", "pcm_s16le", "-ar", "16000", audio_path.replace(".mp3", ".wav")
                ]
                subprocess.run(command_wav, capture_output=True)

    def _extract_key_frame(self, video_path: str, frame_path: str):
        """Extracts a single key frame (at 50% through the chunk) using OpenCV."""
        cap = cv2.VideoCapture(video_path)
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        if total_frames > 0:
            cap.set(cv2.CAP_PROP_POS_FRAMES, total_frames // 2)
            ret, frame = cap.read()
            if ret:
                cv2.imwrite(frame_path, frame)
        cap.release()

    def _default_report(self, analysis: dict, transcript: str):
        print("\n--- Segment Analysis ---")
        print(f"Transcript Snippet: {transcript[:100]}...")
        print(f"Summary: {analysis.get('summary')}")
        print(f"Trending: {', '.join(analysis.get('trending_topics', []))}")
        print("------------------------\n")

    def answer_question(self, question: str) -> str:
        """Answers a question using the archive and Groq."""
        context = self.archive_manager.get_full_context()
        return self.groq_client.answer_question(question, context)
