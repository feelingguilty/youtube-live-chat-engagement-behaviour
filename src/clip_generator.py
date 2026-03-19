import subprocess
import os
from datetime import datetime

class ClipGenerator:
    def __init__(self, output_dir: str = "clips"):
        self.output_dir = output_dir
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def generate_clip(self, video_source: str, duration: int, reason: str):
        """Copies the captured chunk as a highlight clip with metadata."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_reason = "".join([c if c.isalnum() else "_" for c in reason[:30]])
        clip_name = f"highlight_{timestamp}_{safe_reason}.mp4"
        clip_path = os.path.join(self.output_dir, clip_name)
        
        print(f"🎬 Generating highlight clip: {clip_path}...")
        # Since we already have the chunk, we can just copy it or rename it.
        # However, in a real system, we might want to trim or add overlays.
        # For now, let's just copy the chunk.
        import shutil
        shutil.copy2(video_source, clip_path)
        
        # Save metadata
        meta_path = clip_path + ".txt"
        with open(meta_path, "w") as f:
            f.write(f"Reason: {reason}\nTimestamp: {timestamp}\nSource: {video_source}")
            
        return clip_path
