"""
HTTP wrapper exposing the same tools as plain REST endpoints.
Useful for (a) demos in an interview and (b) systems that don't speak MCP yet.
"""
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="ToolBridge HTTP", version="0.1.0")

ALLOWED_DIRS = {".", "./data", "./public"}


class WeatherReq(BaseModel):
    city: str


class ListFilesReq(BaseModel):
    directory: str = "."


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/tools/get_weather")
def tool_get_weather(req: WeatherReq):
    if not req.city.strip():
        raise HTTPException(400, "city is required")
    return {"city": req.city, "weather": f"{req.city}: 28C, partly cloudy, humidity 62%."}


@app.post("/tools/list_files")
def tool_list_files(req: ListFilesReq):
    if req.directory not in ALLOWED_DIRS:
        raise HTTPException(403, f"directory '{req.directory}' not allowed")
    p = Path(req.directory)
    if not p.exists():
        raise HTTPException(404, f"directory not found: {req.directory}")
    return {"directory": req.directory,
            "files": [f.name for f in p.iterdir() if f.is_file()]}
