# Copyright (c) 2026 Jonathon Maes. All rights reserved.
# Owner: Jonathon Maes | Jonathon Maes World Wide Empire (JMWWE)

import hmac
import os
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import FileResponse

APP_DIR = Path(__file__).resolve().parent
AUTH_TOKEN = os.getenv("GORDON_AUTH_TOKEN")

app = FastAPI(title="Gordon Live Telemetry API", version="1.1.0")
PROCESS_STARTED_AT = time.monotonic()

def require_auth(
    supplied_token: Annotated[str | None, Header(alias="X-Gordon-Auth-Token")] = None,
) -> None:
    if not AUTH_TOKEN:
        raise HTTPException(status_code=503, detail="API token is not configured.")
    if supplied_token is None or not hmac.compare_digest(supplied_token, AUTH_TOKEN):
        raise HTTPException(status_code=401, detail="Invalid or missing API token.")


@app.get("/")
def root():
    return FileResponse(APP_DIR / "index.html")


@app.get("/gordon-radar.html")
def gordon_radar():
    return FileResponse(APP_DIR / "gordon-radar.html")


@app.get("/maes-exchange.html")
def maes_exchange():
    return FileResponse(APP_DIR / "maes-exchange.html")


@app.get("/api/status", dependencies=[Depends(require_auth)])
def get_status():
    return {
        "status": "online",
        "service": "gordon-api",
        "uptime_seconds": round(time.monotonic() - PROCESS_STARTED_AT, 2),
    }


def get_process_rss_bytes() -> int | None:
    status_path = Path("/proc/self/status")
    if not status_path.exists():
        return None
    for line in status_path.read_text().splitlines():
        if line.startswith("VmRSS:"):
            return int(line.split()[1]) * 1024
    return None


@app.get("/api/telemetry", dependencies=[Depends(require_auth)])
def get_telemetry():
    return {
        "source": "gordon-api-process",
        "scope": "API process only; no external sensors or radio interfaces are accessed",
        "observed_at": datetime.now(timezone.utc).isoformat(),
        "readings": {
            "process_uptime_seconds": round(time.monotonic() - PROCESS_STARTED_AT, 2),
            "process_cpu_seconds": round(time.process_time(), 2),
            "process_rss_bytes": get_process_rss_bytes(),
        },
    }
