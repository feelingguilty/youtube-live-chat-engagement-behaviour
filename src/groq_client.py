import os
import json
import base64
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

class GroqClient:
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv("GROQ_API_KEY")
        if not self.api_key:
            # We'll raise this later during use to allow user to add it to .env
            pass
        
        self.client = Groq(api_key=self.api_key) if self.api_key else None

    def _ensure_client(self):
        if not self.client:
            self.api_key = os.getenv("GROQ_API_KEY")
            if not self.api_key:
                raise ValueError("GROQ_API_KEY must be set in .env")
            self.client = Groq(api_key=self.api_key)

    def transcribe_audio(self, audio_path: str) -> str:
        """Transcribes audio using Groq Whisper."""
        self._ensure_client()
        if not os.path.exists(audio_path):
            return "[No audio transcribed: file missing]"
        
        with open(audio_path, "rb") as file:
            try:
                transcription = self.client.audio.transcriptions.create(
                    file=(audio_path, file.read()),
                    model="whisper-large-v3",
                    response_format="text"
                )
                return transcription
            except Exception as e:
                return f"[Transcription error: {e}]"

    def describe_image(self, image_path: str) -> str:
        """Describes an image using Groq Llama-3.2 Vision."""
        self._ensure_client()
        if not os.path.exists(image_path):
            return "[No visual description: frame missing]"

        with open(image_path, "rb") as image_file:
            base64_image = base64.b64encode(image_file.read()).decode('utf-8')

        try:
            # Reverting to a known vision model. llama-3.2-11b-vision-preview is the standard.
            completion = self.client.chat.completions.create(
                model="llama-4-scout-17b-16e-instruct",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": "Describe what is happening in this frame from a live stream segment."},
                            {
                                "type": "image_url",
                                "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"},
                            },
                        ],
                    }
                ],
                max_tokens=300,
            )
            return completion.choices[0].message.content
        except Exception as e:
            return f"[Vision analysis error: {e}]"

    def analyze_multimodal_data(self, transcript: str, visual_context: str, chat_context: str, previous_summary: str = "") -> dict:
        """Synthesizes multimodal data using Groq Llama-3-70b."""
        self._ensure_client()
        
        prompt = f"""
        You are an advanced Real-time Multi-Modal AI Agent for a live stream.
        I will provide you with a transcript of the last 30 seconds, a visual description of key frames, and recent chat messages.
        
        Audio Transcript:
        {transcript}
        
        Visual Description:
        {visual_context}
        
        Recent Chat Context:
        {chat_context}
        
        Previous Summary:
        {previous_summary}
        
        Perform the following tasks:
        1. "summary": A 1-2 sentence summary of what's happening.
        2. "is_highlight": Boolean, true if this is a key moment (excitement, big event, funny, etc.).
        3. "highlight_reason": Why is this a highlight?
        4. "trending_topics": List of top 3 trending topics based on content and chat.
        5. "key_moments": List of specific moments or actions observed.
        6. "streamer_patterns": Any recurring patterns or catchphrases noticed.
        7. "metadata": Generate relevant tags and a title for this segment.
        
        Respond STRICTLY in JSON format.
        """
        
        completion = self.client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You are a helpful AI that strictly outputs JSON."},
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"}
        )
        
        return json.loads(completion.choices[0].message.content)

    def answer_question(self, question: str, archive_context: str) -> str:
        """Answers a question based on the archived stream content."""
        self._ensure_client()
        prompt = f"""
        Based on the following archived content from a live stream, answer the user's question.
        
        Archive Context:
        {archive_context}
        
        Question: {question}
        """
        completion = self.client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}]
        )
        return completion.choices[0].message.content
