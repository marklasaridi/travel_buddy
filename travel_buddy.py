import subprocess
from pathlib import Path

import typer
from app import start_server


cli = typer.Typer()


@cli.command()
def serve(
    host: str = typer.Option("127.0.0.1", "--host", help="Host to bind"),
    port: int = typer.Option(8080, "--port", help="Port to bind"),
    content: str = typer.Option(
        "./videos", "--content", help="Folder with downloaded videos"
    ),
):
    start_server(host=host, port=port, content_folder=content)


@cli.command()
def download_videos(
    urls: str = typer.Option(
        "./urls.txt", "--urls", help="Text file with urls to download (one per line)"
    ),
    output_folder: str = typer.Option(
        "./videos", "--output", help="Folder to download videos to"
    ),
):
    output = Path(output_folder)
    output.mkdir(parents=True, exist_ok=True)

    # yt-dlp -f bestvideo+bestaudio --merge-output-format mp4 --write-info-json --write-thumbnail --embed-thumbnail -o "%(id)s.%(ext)s" -a urls.txt
    subprocess.run(
        [
            "yt-dlp",
            "-f",
            "bestvideo+bestaudio",
            "--merge-output-format",
            "mp4",
            "--write-info-json",
            "--write-thumbnail",
            "--embed-thumbnail",
            "-o",
            f"{output.as_posix()}/%(id)s.%(ext)s",
            "-a",
            urls,
        ]
    )


if __name__ == "__main__":
    cli()
