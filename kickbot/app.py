"""Kick Stream Monitor — local FastAPI dashboard."""

from __future__ import annotations

import threading
import time
from pathlib import Path
from typing import Any, Optional

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

from accounts import generate_aliases, load_accounts
from bot_engine import KickBot
from state import registry

app = FastAPI(title="Kick Stream Monitor")

_bots: dict[int, KickBot] = {}
_bots_lock = threading.Lock()
_BASE_DIR = Path(__file__).resolve().parent


class StartRequest(BaseModel):
    url: str
    count: int = Field(default=10, ge=1, le=500)
    headless: bool = True


def _load_proxies(path: Optional[Path] = None) -> list[str]:
    p = path or (_BASE_DIR / "proxies.txt")
    if not p.exists():
        return []
    proxies: list[str] = []
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            proxies.append(line)
    return proxies


@app.get("/", response_class=HTMLResponse)
def index() -> HTMLResponse:
    html_path = _BASE_DIR / "index.html"
    return HTMLResponse(content=html_path.read_text(encoding="utf-8"))


@app.post("/api/start")
def start_bots(body: StartRequest) -> dict[str, Any]:
    url = (body.url or "").strip()
    if "kick.com" not in url.lower():
        raise HTTPException(status_code=400, detail="URL must contain kick.com")
    if not (1 <= body.count <= 500):
        raise HTTPException(status_code=400, detail="count must be between 1 and 500")

    with _bots_lock:
        if _bots:
            raise HTTPException(
                status_code=400,
                detail="Bots already running. Stop them first.",
            )

    accounts_path = _BASE_DIR / "accounts.csv"
    accounts = load_accounts(str(accounts_path))
    if accounts:
        accounts_file = "accounts.csv"
        accounts = accounts[: body.count]
    else:
        accounts_file = "aliases"
        accounts = generate_aliases(body.count)
    proxies = _load_proxies()

    # headless checkbox in UI is "Show browser windows" — when True, headless=False
    # API field is named headless; UI sends the inverted checkbox value.
    headless = body.headless

    started = 0
    for i, acct in enumerate(accounts):
        bot_id = i + 1
        proxy = proxies[i % len(proxies)] if proxies else None
        bot = KickBot(
            bot_id=bot_id,
            email=acct["email"],
            password=acct["password"],
            proxy=proxy,
            headless=headless,
        )
        with _bots_lock:
            _bots[bot_id] = bot
        registry.update(
            bot_id,
            email=acct["email"],
            status="queued",
            error="",
            uptime_seconds=0,
            started_at=None,
        )

        def _target(b: KickBot = bot, stream: str = url) -> None:
            try:
                b.run(stream)
            except Exception as exc:
                registry.update(b.bot_id, status="error", error=str(exc)[:120])

        t = threading.Thread(target=_target, daemon=True)
        t.start()
        started += 1

        # Critical: stagger launches exactly 2.5 seconds apart
        if i < len(accounts) - 1:
            time.sleep(2.5)

    return {
        "started": started,
        "accounts_file": accounts_file,
        "proxy_count": len(proxies),
    }


@app.post("/api/stop")
def stop_bots() -> dict[str, Any]:
    with _bots_lock:
        bots = list(_bots.values())
        _bots.clear()
    for bot in bots:
        try:
            bot.stop()
        except Exception:
            pass
    registry.clear()
    return {"ok": True, "stopped": len(bots)}


@app.get("/api/status")
def status() -> dict[str, Any]:
    snap = registry.snapshot()
    bots_list = list(snap.values())
    live_count = sum(1 for b in bots_list if b.get("status") == "live")
    error_count = sum(1 for b in bots_list if b.get("status") == "error")
    return {
        "bots": bots_list,
        "live_count": live_count,
        "total": len(bots_list),
        "error_count": error_count,
        "proxy_count": len(_load_proxies()),
    }


@app.get("/api/health")
def health() -> dict[str, bool]:
    return {"ok": True}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000,
        log_level="warning",
    )
