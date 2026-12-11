import os
import re
import sqlite3
import threading
import time
import traceback
import uuid
import webbrowser
from pathlib import Path

from dotenv import load_dotenv, set_key

base_dir = Path(__file__).resolve().parent
env_file = base_dir / ".env"
load_dotenv(env_file) or load_dotenv(base_dir.parent / "v1" / ".env")

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from api import search_areas
from core import data
from pipeline import run_search, SearchError, output_dir

ui_langs = ("en", "es", "fr", "it", "de")
categories_db = base_dir / "storage" / "categories.db"
static_dir = base_dir / "static"
email_pattern = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

app = FastAPI(title="BusinessFinder")


@app.middleware("http")
async def no_cache_static(request, call_next):
    response = await call_next(request)
    if request.url.path == "/" or request.url.path.startswith("/static"):
        response.headers["Cache-Control"] = "no-cache"
    return response

app.mount("/static", StaticFiles(directory=static_dir), name="static")

jobs = {}
jobs_lock = threading.Lock()

stage_weights = {
    "prepare": 2,
    "translate": 5,
    "country_area": 8,
    "places": 10,
    "places_found": 18,
    "scrape": 20,
    "pois": 76,
    "geo": 84,
    "order": 92,
    "files": 96,
}


class AreaQuery(BaseModel):
    country: str
    query: str
    lang: str = "en"


class SearchRequest(BaseModel):
    lang: str = "en"
    country: str
    area: dict | None = None
    sectors: list[str]
    include: list[str] = []
    exclude: list[str] = []
    columns: list[str] = []
    phase: str | None = None


@app.get("/")
def index():
    return FileResponse(static_dir / "index.html")


@app.get("/api/countries")
def countries():
    return [{"name": name, "iso": info["iso"]} for name, info in data["countries"].items()]


@app.get("/api/sectors")
def sectors(lang: str = "en"):
    lang = lang if lang in ui_langs else "en"
    with sqlite3.connect(categories_db) as conn:
        rows = conn.execute(
            f"SELECT ql_category, ql_name, name_{lang}, field_{lang}, activity_{lang} FROM categories ORDER BY id"
        ).fetchall()
    return [
        {"tag": f"{k}={v}", "name": name, "field": field, "activity": activity}
        for k, v, name, field, activity in rows
    ]


@app.post("/api/areas")
def areas(body: AreaQuery):
    info = data["countries"].get(body.country)
    if not info:
        raise HTTPException(404, "unknown_country")
    lang = body.lang if body.lang in ui_langs else "en"
    results = search_areas(info["iso"], lang, body.query, info.get("admin_levels", {}))
    return [
        {
            "area_id": r["area_id"],
            "name": r["name"],
            "display_name": r["display_name"],
            "type": r["type"],
            "admin_level": r["admin_level"],
        }
        for r in results[:100]
    ]


def update_job(job_id, **changes):
    with jobs_lock:
        jobs[job_id].update(changes)


def run_job(job_id, params):
    def report(event, **info):
        pct = stage_weights.get(event)
        if event == "scrape" and info.get("total"):
            pct = 20 + 55 * info["done"] / info["total"]
        changes = {"stage": event, "info": info}
        if pct is not None:
            changes["progress"] = max(jobs[job_id]["progress"], round(pct, 1))
        update_job(job_id, **changes)

    try:
        result = run_search(job_id, params, report)
        update_job(job_id, status="done", stage="done", progress=100, result=result, finished=time.time())
    except SearchError as e:
        update_job(job_id, status="error", error=e.code, finished=time.time())
    except Exception:
        traceback.print_exc()
        update_job(job_id, status="error", error="unexpected", finished=time.time())


def valid_email(email):
    return bool(email_pattern.match(email)) and not email.endswith("@example.com")


def current_email():
    email = os.getenv("USER_EMAIL", "").strip()
    return email if valid_email(email) else ""


class EmailSetting(BaseModel):
    email: str


@app.get("/api/settings")
def get_settings():
    email = current_email()
    return {"email": email, "configured": bool(email)}


@app.post("/api/settings")
def save_settings(body: EmailSetting):
    email = body.email.strip()
    if not valid_email(email):
        raise HTTPException(400, "invalid_email")
    env_file.touch(exist_ok=True)
    set_key(str(env_file), "USER_EMAIL", email, quote_mode="never")
    os.environ["USER_EMAIL"] = email
    return {"email": email, "configured": True}


@app.post("/api/search")
def start_search(body: SearchRequest):
    if not current_email():
        raise HTTPException(400, "no_email")
    with jobs_lock:
        if any(j["status"] == "running" for j in jobs.values()):
            raise HTTPException(409, "busy")
        job_id = uuid.uuid4().hex[:12]
        jobs[job_id] = {"status": "running", "stage": "queued", "progress": 0, "info": {}, "started": time.time()}

    threading.Thread(target=run_job, args=(job_id, body.model_dump()), daemon=True).start()
    return {"job_id": job_id}


@app.get("/api/jobs/{job_id}")
def job_status(job_id: str):
    with jobs_lock:
        job = jobs.get(job_id)
        if not job:
            raise HTTPException(404, "unknown_job")
        return dict(job)


@app.get("/api/jobs/{job_id}/download/{kind}")
def download(job_id: str, kind: str, empty: bool = True, relevance: str = "everything"):
    with jobs_lock:
        job = jobs.get(job_id)
    if not job or job.get("status") != "done":
        raise HTTPException(404, "not_ready")

    base_name = job["result"]["base_name"]
    job_dir = output_dir / job_id
    if kind == "csv":
        if relevance not in job["result"]["csv"]:
            raise HTTPException(404, "unknown_filter")
        path = job_dir / f"results_{relevance}_{'all' if empty else 'filled'}.csv"
        filename = f"businessfinder_{base_name}.csv"
        media = "text/csv"
    elif kind == "json":
        path = job_dir / "chains.json"
        filename = f"businessfinder_{base_name}_chains.json"
        media = "application/json"
    else:
        raise HTTPException(404, "unknown_file")
    return FileResponse(path, media_type=media, filename=filename)


if __name__ == "__main__":
    import uvicorn

    host = os.getenv("HOST", "127.0.0.1")
    port = int(os.getenv("PORT", "8000"))
    if os.getenv("OPEN_BROWSER", "1") == "1":
        threading.Timer(1.2, lambda: webbrowser.open(f"http://{host}:{port}")).start()
    uvicorn.run(app, host=host, port=port)
