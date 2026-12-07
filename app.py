import math
import os
import random
import socket
import struct
import subprocess
import sys
import threading
import webbrowser
import zlib
from datetime import date, timedelta
from pathlib import Path

import requests
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

HOST, PORT = "127.0.0.1", 5000
URL = f"http://{HOST}:{PORT}"
APP_DIR = Path(__file__).resolve().parent
IS_WINDOWS = os.name == "nt"

# Optional: YouTube Data API key (subscriber count eka fetch karanna)
YT_API_KEY = os.getenv("YT_API_KEY", "")

# YouTube monetization requirements (approximate). YouTube changes these
# sometimes, so always confirm on the official YouTube Partner Program page.
#   followers     -> minimum subscribers
#   watch_minutes -> valid public watch minutes needed inside window_days
#   views         -> valid views needed inside window_days
#   window_days   -> the rolling window the goal is measured in
PROGRAMS = {
    "youtube_long": {
        "label": "YouTube Long-form (YPP)",
        "followers": 1000,
        "watch_minutes": 4000 * 60,
        "window_days": 365,
    },
    "youtube_shorts": {
        "label": "YouTube Shorts",
        "followers": 1000,
        "views": 10_000_000,
        "window_days": 90,
    },
}

QUOTES = [
    "Every video is a lottery ticket. Keep buying tickets. 🎟️",
    "Consistency beats luck. Upload again.",
    "Nobody started with 1000 subs. Everyone started with video #1.",
    "Your 10th video will be better than your 1st. Keep going.",
    "Watch time is built one viewer at a time.",
    "Done is better than perfect. Hit upload. 🚀",
]


def is_local_ajax():
    """Block cross-site calls to sensitive endpoints.

    Browsers cannot add a custom header to a cross-origin request without a
    CORS preflight (which this app never approves), so only our own page passes.
    """
    return request.headers.get("X-CreatorDash") == "1"


# ---------------------------------------------------------------------------
# Desktop shortcut (Windows)
# ---------------------------------------------------------------------------
def _png_chunk(tag: bytes, data: bytes) -> bytes:
    body = tag + data
    return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)


def build_icon(path: Path, size: int = 256) -> None:
    """Draw a red rounded square with a white play button and save it as .ico
    (pure standard library, so no Pillow needed)."""
    radius = size // 5
    x0, x1, cy, half = size * 0.38, size * 0.74, size * 0.5, size * 0.22
    ss = 3  # 3x3 supersampling for smooth edges

    def in_square(px, py):
        dx = max(radius - px, px - (size - radius), 0)
        dy = max(radius - py, py - (size - radius), 0)
        return dx * dx + dy * dy <= radius * radius

    def in_play(px, py):
        return x0 <= px <= x1 and abs(py - cy) <= half * (x1 - px) / (x1 - x0)

    raw = bytearray()
    for y in range(size):
        raw.append(0)  # PNG filter: none
        for x in range(size):
            inside = white = 0
            for sy in range(ss):
                for sx in range(ss):
                    px, py = x + (sx + 0.5) / ss, y + (sy + 0.5) / ss
                    if in_square(px, py):
                        inside += 1
                        if in_play(px, py):
                            white += 1
            if inside == 0:
                raw += b"\x00\x00\x00\x00"
                continue
            w = white / inside
            r = 255
            g = round(255 * w)
            b = round(51 + (255 - 51) * w)
            raw += bytes((r, g, b, round(255 * inside / (ss * ss))))

    png = (
        b"\x89PNG\r\n\x1a\n"
        + _png_chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0))
        + _png_chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        + _png_chunk(b"IEND", b"")
    )
    # ICO container holding one PNG image (width/height 0 = 256)
    ico = struct.pack("<HHH", 0, 1, 1) + struct.pack("<BBBBHHII", 0, 0, 0, 0, 1, 32, len(png), 22) + png
    path.write_bytes(ico)


def create_desktop_shortcut() -> str:
    """Create 'CreatorDash Pro.lnk' on the user's Desktop (OneDrive-safe)."""
    icon = APP_DIR / "creatordash.ico"
    if not icon.exists():
        build_icon(icon)

    python = Path(sys.executable)
    pythonw = python.with_name("pythonw.exe")  # no black console window
    target = pythonw if pythonw.exists() else python

    ps_script = r"""
$ws = New-Object -ComObject WScript.Shell
$desktop = [Environment]::GetFolderPath('Desktop')
$lnk = $ws.CreateShortcut((Join-Path $desktop 'CreatorDash Pro.lnk'))
$lnk.TargetPath = $env:CD_TARGET
$lnk.Arguments = $env:CD_ARGS
$lnk.WorkingDirectory = $env:CD_DIR
$lnk.IconLocation = $env:CD_ICON
$lnk.Description = 'CreatorDash Pro - YouTube monetization planner'
$lnk.Save()
Write-Output $lnk.FullName
"""
    env = dict(
        os.environ,
        CD_TARGET=str(target),
        CD_ARGS=f'"{APP_DIR / "app.py"}"',
        CD_DIR=str(APP_DIR),
        CD_ICON=str(icon),
    )
    done = subprocess.run(
        ["powershell", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", ps_script],
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
        creationflags=0x08000000,  # CREATE_NO_WINDOW
    )
    if done.returncode != 0:
        raise RuntimeError((done.stderr or done.stdout or "PowerShell failed").strip())
    return done.stdout.strip()


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/system")
def api_system():
    return jsonify(windows=IS_WINDOWS)


@app.route("/api/shortcut", methods=["POST"])
def api_shortcut():
    if not IS_WINDOWS:
        return jsonify(error="Desktop shortcuts are only supported on Windows."), 400
    if not is_local_ajax():
        return jsonify(error="Request blocked."), 403
    try:
        path = create_desktop_shortcut()
    except Exception as exc:  # noqa: BLE001 - show the reason to the user
        return jsonify(error=f"Could not create the shortcut: {exc}"), 500
    return jsonify(ok=True, path=path)


@app.route("/api/shutdown", methods=["POST"])
def api_shutdown():
    if not is_local_ajax():
        return jsonify(error="Request blocked."), 403
    # Give the response time to reach the browser, then stop the server.
    threading.Timer(0.5, lambda: os._exit(0)).start()
    return jsonify(ok=True)


def _num(d, key, default, *aliases):
    """Read a finite number from the request body (a few key names allowed)."""
    for k in (key, *aliases):
        if k in d:
            value = float(d[k])
            break
    else:
        value = float(default)
    if not math.isfinite(value):
        raise ValueError(key)
    return value


@app.route("/api/programs")
def api_programs():
    """Monetization rules. The frontend builds its goals from this, so the
    numbers only live in PROGRAMS above."""
    return jsonify(
        [
            {
                "key": key,
                "label": p["label"],
                "window_days": p["window_days"],
                "followers": p.get("followers", 0),
                "watch_hours": p["watch_minutes"] / 60 if "watch_minutes" in p else None,
                "views": p.get("views"),
            }
            for key, p in PROGRAMS.items()
        ]
    )


@app.route("/api/plan", methods=["POST"])
def api_plan():
    d = request.get_json(silent=True) or {}
    program = PROGRAMS.get(d.get("program", "youtube_long"))
    if program is None:
        return jsonify(error="Program not found."), 400

    try:
        followers = max(0, int(_num(d, "followers", 0, "subscribers")))
        followers_per_video = max(0.0, _num(d, "followers_per_video", 0))
        watch_minutes = max(0.0, _num(d, "watch_minutes", 0))      # watch minutes inside the current window
        views_in_window = max(0.0, _num(d, "views_in_window", 0))  # views inside the current window
        video_len = _num(d, "video_length_min", 60)
        views_per_video = _num(d, "views_per_video", 5000)
        retention = _num(d, "retention_pct", 40) / 100
        per_week = _num(d, "uploads_per_week", 1)
    except (TypeError, ValueError):
        return jsonify(error="Please enter valid numbers."), 400

    if views_per_video <= 0 or per_week <= 0:
        return jsonify(error="Views per video and uploads per week must be above 0."), 400
    if "watch_minutes" in program and (video_len <= 0 or not 0 < retention <= 1):
        return jsonify(error="Check video length and retention (1-100%)."), 400

    window_days = program["window_days"]
    # How many videos you can publish inside a single window at your upload rate.
    window_capacity = per_week * (window_days / 7)

    needs = {}      # requirement -> videos still needed to meet it
    progress = []   # 0..1 for each requirement

    # Subscribers
    sub_target = program.get("followers", 0)
    followers_left = max(0, sub_target - followers)
    progress.append(min(1.0, followers / sub_target) if sub_target else 1.0)
    followers_unknown = False
    if followers_left > 0:
        if followers_per_video > 0:
            needs["subscribers"] = math.ceil(followers_left / followers_per_video)
        else:
            followers_unknown = True  # can't estimate without subs gained per video

    # Watch time: one video's watch minutes = views × length(min) × retention
    if "watch_minutes" in program:
        target = program["watch_minutes"]
        minutes_per_video = views_per_video * video_len * retention
        progress.append(min(1.0, watch_minutes / target))
        left = max(0.0, target - watch_minutes)
        if left > 0:
            needs["watch time"] = math.ceil(left / minutes_per_video)

    # Views
    if "views" in program:
        target = program["views"]
        progress.append(min(1.0, views_in_window / target))
        left = max(0.0, target - views_in_window)
        if left > 0:
            needs["views"] = math.ceil(left / views_per_video)

    videos_needed = max(needs.values(), default=0)
    weeks_needed = math.ceil(videos_needed / per_week) if videos_needed else 0
    target_date = date.today() + timedelta(weeks=weeks_needed)

    return jsonify(
        program=program["label"],
        quote=random.choice(QUOTES),
        followers_left=followers_left,
        followers_unknown=followers_unknown,
        progress_pct=round(min(progress) * 100, 1),
        videos_needed=videos_needed,
        weeks_needed=weeks_needed,
        target_date=target_date.isoformat(),
        window_capacity=round(window_capacity, 1),
        feasible=videos_needed <= window_capacity,
        eligible=videos_needed == 0 and not followers_unknown,
        bottleneck=max(needs, key=needs.get) if needs else None,
    )


@app.route("/api/channel")
def api_channel():
    if not is_local_ajax():  # this endpoint spends the YouTube API quota
        return jsonify(error="Request blocked."), 403
    handle = request.args.get("handle", "").strip()
    if not YT_API_KEY:
        return jsonify(error="Set the YT_API_KEY environment variable first."), 400
    if not handle:
        return jsonify(error="Enter a channel handle (e.g. @MrBeast)."), 400
    if not handle.startswith("@"):
        handle = "@" + handle

    try:
        r = requests.get(
            "https://www.googleapis.com/youtube/v3/channels",
            params={"part": "snippet,statistics", "forHandle": handle, "key": YT_API_KEY},
            timeout=10,
        )
        data = r.json()
    except (requests.RequestException, ValueError):
        return jsonify(error="Could not reach the YouTube API."), 502
    if not r.ok:
        reason = (data.get("error") or {}).get("message", "YouTube API error")
        return jsonify(error=reason), 502

    items = data.get("items", [])
    if not items:
        return jsonify(error="Channel not found."), 404

    item = items[0]
    stats = item.get("statistics", {})
    hidden = bool(stats.get("hiddenSubscriberCount"))
    return jsonify(
        title=item["snippet"]["title"],
        subscribers=None if hidden else int(stats.get("subscriberCount", 0)),
        hidden_subscribers=hidden,
        views=int(stats.get("viewCount", 0)),
        videos=int(stats.get("videoCount", 0)),
    )


def port_in_use() -> bool:
    with socket.socket() as s:
        s.settimeout(0.5)
        return s.connect_ex((HOST, PORT)) == 0


if __name__ == "__main__":
    debug = "--debug" in sys.argv  # dev only: python app.py --debug

    # pythonw.exe (used by the desktop shortcut) has no console, so give
    # stdout/stderr somewhere harmless to write.
    if sys.stdout is None:
        sys.stdout = open(os.devnull, "w")
    if sys.stderr is None:
        sys.stderr = open(os.devnull, "w")

    # Already running (e.g. shortcut double-clicked twice)? Just open the page.
    if not debug and port_in_use():
        webbrowser.open(URL)
        sys.exit(0)

    # Debug mode starts a reloader child process; only open the browser from the parent process.
    if os.environ.get("WERKZEUG_RUN_MAIN") != "true":
        threading.Timer(1.5, lambda: webbrowser.open(URL)).start()
    app.run(debug=debug, use_reloader=debug, host=HOST, port=PORT)