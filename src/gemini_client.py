import os
import json
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

class GeminiClient:
    def __init__(self, api_key: str = None, model_id: str = "gemini-2.0-flash"):
        self.api_key = api_key or os.getenv("GOOGLE_API_KEY")
        if not self.api_key:
            raise ValueError("GOOGLE_API_KEY must be set in .env or passed to the constructor.")
        
        self.client = genai.Client(api_key=self.api_key)
        self.model_id = model_id

    def analyze_multimodal_chunk(self, video_path: str, chat_context: str, previous_summary: str = "") -> dict:
        """Analyzes a video chunk along with recent chat context."""
        print(f"🧠 Gemini is analyzing multimodal chunk: {video_path}...")
        
        # Upload video
        video_file = self.client.files.upload(file=video_path)
        
        prompt = f"""
        You are an advanced Real-time Multi-Modal AI Agent for a live stream.
        Analyze the provided video chunk (which includes audio) and the recent chat messages.
        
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
        
        try:
            response = self.client.models.generate_content(
                model=self.model_id,
                contents=[prompt, video_file],
                config=types.GenerateContentConfig(
                    response_mime_type="application/json"
                )
            )
            result = json.loads(response.text)
        except Exception as e:
            print(f"Gemini API Error: {e}")
            result = {"error": str(e)}
        finally:
            # Cleanup
            self.client.files.delete(name=video_file.name)
            
        return result

    def answer_question(self, question: str, archive_context: str) -> str:
        """Answers a question based on the archived stream content."""
        prompt = f"""
        Based on the following archived content from a live stream, answer the user's question.
        
        Archive Context:
        {archive_context}
        
        Question: {question}
        """
        response = self.client.models.generate_content(
            model=self.model_id,
            contents=prompt
        )
        return response.text.strip()
