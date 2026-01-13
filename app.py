import json

from pathlib import Path

import uvicorn

from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates


VIDEOS_DIR = Path("./vid")
CHUNK_SIZE = 1024 * 1024

app = FastAPI()
app.mount("/css", StaticFiles(directory="css"), name="css")

templates = Jinja2Templates(directory="templates")


@app.get("/")
def index(request: Request):
    print(VIDEOS_DIR)
    videos_dir = VIDEOS_DIR
    video_files = [v for v in videos_dir.glob("*.mp4")]
    thumbnails = [thumb for thumb in videos_dir.glob("*.webp")]
    metadata = [md for md in videos_dir.glob("*.json")]
    videos = []

    for vid, thumb, md in zip(video_files, thumbnails, metadata):
        with open(md.as_posix(), "r", encoding="utf-8") as f:
            data = json.loads(f.read())
            title = data["title"]
            channel = data["channel"]
            video_id = data["id"]
            duration = data["duration_string"]

        videos.append(
            {
                "id": video_id,
                "title": title,
                "channel": channel,
                "path": vid.as_posix(),
                "thumb": thumb.as_posix(),
                "duration": duration,
            }
        )

    return templates.TemplateResponse(
        "index.html", {"request": request, "videos": videos}
    )


@app.get("/watch")
def watch(request: Request, id: str):
    videos_dir = VIDEOS_DIR
    video_file = [v for v in videos_dir.glob("*.mp4") if v.stem == id][0]
    thumbnail = [thumb for thumb in videos_dir.glob("*.webp") if thumb.stem == id][0]
    metadata = [md for md in videos_dir.glob("*.json") if md.stem == f"{id}.info"][0]

    with open(metadata.as_posix(), "r", encoding="utf-8") as f:
        data = json.loads(f.read())
        title = data["title"]
        description = data["description"]

    video = {
        "id": id,
        "title": title,
        "path": video_file.as_posix(),
        "thumb": thumbnail.as_posix(),
        "description": description,
    }
    return templates.TemplateResponse(
        "watch.html", {"request": request, "video": video}
    )


@app.get("/backend/stream")
def stream(id: str):
    videos_dir = VIDEOS_DIR
    video_file = [v for v in videos_dir.glob("*.mp4") if v.stem == id][0]

    def iterfile(file_path: str):
        with open(file_path, "rb") as f:
            while True:
                chunk = f.read(CHUNK_SIZE)
                if not chunk:
                    break
                yield chunk

    return StreamingResponse(iterfile(video_file.as_posix()))


@app.get("/backend/download")
def download(id: str):
    videos_dir = VIDEOS_DIR
    video_file = [v for v in videos_dir.glob("*.mp4") if v.stem == id][0]
    metadata = [md for md in videos_dir.glob("*.json") if md.stem == f"{id}.info"][0]

    with open(metadata.as_posix(), "r", encoding="utf-8") as f:
        data = json.loads(f.read())
        title = data["title"]

    return FileResponse(
        video_file.as_posix(),
        media_type="application/octet-stream",
        filename=f"{title}.mp4",
    )


def start_server(host: str, port: int, content_folder: str):
    global VIDEOS_DIR
    VIDEOS_DIR = Path(content_folder)
    app.mount(
        f"/{VIDEOS_DIR.stem}",
        StaticFiles(directory=VIDEOS_DIR.stem),
        name=VIDEOS_DIR.stem,
    )
    uvicorn.run(app, host=host, port=port)


if __name__ == "__main__":
    start_server("./vid")
