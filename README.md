# YouTube Summarizer

A Python-based CLI tool that summarizes YouTube videos and livestreams by analyzing them in 20-second segments using Gemini AI.

## Features
-   Supports both standard YouTube videos and livestreams.
-   Segments content into customizable intervals (default: 20 seconds).
-   Generates both segment-by-segment summaries and a final cohesive summary.
-   Uses Gemini 1.5 Flash for fast and efficient summarization.

## File Structure
```
yt_summarizer/
├── .env                # API Key configuration
├── requirements.txt    # Dependencies
├── main.py             # CLI Entry point
└── src/                # Core logic
    ├── youtube_client.py   # YouTube API interaction
    ├── processor.py        # Logic for segmenting and orchestration
    └── gemini_client.py    # Gemini API wrapper
```

## Setup

1.  **Clone or create the directory structure.**
2.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```
3.  **Configure API Key:**
    Create a `.env` file in the `yt_summarizer` directory:
    ```
    GOOGLE_API_KEY=your_gemini_api_key_here
    ```

## Usage

Run the script from the `yt_summarizer` directory:

```bash
python main.py "https://www.youtube.com/watch?v=VIDEO_ID"
```

### Options:
-   `--gap 20`: Change the analysis interval (default 20s).
-   `--output result.txt`: Save the output to a file.
-   `--final-only`: Only display the final cohesive summary.

## Limitations
-   Currently requires transcripts to be available on the YouTube video.
-   For livestreams, it processes the transcript as it becomes available.
