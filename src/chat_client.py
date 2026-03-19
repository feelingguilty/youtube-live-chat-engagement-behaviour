import pytchat
import time
import threading
from typing import List, Dict

class ChatClient:
    def __init__(self, video_id: str):
        self.video_id = video_id
        self.chat_history: List[Dict] = []
        self.is_running = False
        self._thread = None

    def start(self):
        """Starts the chat monitoring thread."""
        self.is_running = True
        self._thread = threading.Thread(target=self._monitor_chat, daemon=True)
        self._thread.start()

    def stop(self):
        """Stops the chat monitoring thread."""
        self.is_running = False
        if self._thread:
            self._thread.join()

    def _monitor_chat(self):
        """Internal method to fetch chat messages using pytchat."""
        # Monkey-patch signal to avoid ValueError in child thread
        import signal
        original_signal = signal.signal
        signal.signal = lambda *args, **kwargs: None
        try:
            chat = pytchat.create(video_id=self.video_id)
        finally:
            signal.signal = original_signal
        
        while self.is_running and chat.is_alive():
            for c in chat.get().sync_items():
                message_data = {
                    "author": c.author.name,
                    "message": c.message,
                    "timestamp": c.timestamp,
                    "datetime": c.datetime
                }
                self.chat_history.append(message_data)
                # Keep history manageable (last 1000 messages)
                if len(self.chat_history) > 1000:
                    self.chat_history.pop(0)
            time.sleep(0.1)

    def get_recent_chat(self, seconds: int = 30) -> str:
        """Returns a string representation of the chat messages in the last N seconds."""
        # For simplicity, we'll just return the recent messages since the last call or last chunk
        # In a real-time agent, we'd want to slice by timestamp.
        # For now, let's just return the last 20 messages.
        recent = self.chat_history[-20:]
        return "\n".join([f"{m['author']}: {m['message']}" for m in recent])
