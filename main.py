import typer
from rich.console import Console
from rich.panel import Panel
from src.processor import VideoProcessor
import os
from dotenv import load_dotenv

load_dotenv()

app = typer.Typer()
console = Console()

@app.command()
def run(url: str = typer.Argument(..., help="YouTube Live Stream URL"), 
        chunk_duration: int = typer.Option(30, help="Duration of each analysis chunk in seconds")):
    """Starts the Real-Time Multi-Modal AI Agent."""
    console.print(Panel.fit("🚀 [bold magenta]Real-Time Multi-Modal AI Agent[/bold magenta]", border_style="magenta"))
    
    processor = VideoProcessor(url, chunk_duration=chunk_duration)
    
    def on_progress(analysis):
        console.print(f"\n[bold blue][Segment Analysis][/bold blue]")
        console.print(f"[bold]Summary:[/bold] {analysis.get('summary')}")
        console.print(f"[bold green]Highlight:[/bold green] {analysis.get('is_highlight')} ({analysis.get('highlight_reason', 'N/A')})")
        console.print(f"[bold yellow]Trending:[/bold yellow] {', '.join(analysis.get('trending_topics', []))}")
        console.print(f"[bold cyan]Key Moments:[/bold cyan] {', '.join(analysis.get('key_moments', []))}")
        console.print(f"[italic]Metadata:[/italic] {analysis.get('metadata')}")

    try:
        processor.start_agent(progress_callback=on_progress)
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")

@app.command()
def ask(question: str = typer.Argument(..., help="Question to ask about the stream content")):
    """Asks a question based on the archived stream content."""
    # We assume the default stream for now, or the last one archived.
    # In a more robust system, we would take a db path.
    processor = VideoProcessor("https://dummy.url") # URL not needed for Q&A if archive exists
    
    console.print(f"🤔 [bold cyan]Question:[/bold cyan] {question}")
    with console.status("[bold green]Agent is thinking..."):
        answer = processor.answer_question(question)
    
    console.print(f"\n🤖 [bold magenta]Agent:[/bold magenta]\n{answer}")

if __name__ == "__main__":
    app()