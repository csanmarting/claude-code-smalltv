#!/usr/bin/env python3
"""Show live Claude Code usage on a GeekMagic SmallTV PRO.

Reads the transcript of your active Claude Code session, draws a 240x240 GIF with the
model, effort level, context, tokens and estimated cost, and uploads it over WiFi.
Works on the stock firmware. Nothing leaves your local network.

  python smalltv_claude.py --preview   write preview.gif only, no device needed
  python smalltv_claude.py --find      print the address, model and firmware, change nothing
  python smalltv_claude.py --setup     first time: upload and leave the picture app on screen
  python smalltv_claude.py --once      draw and upload once
  python smalltv_claude.py             keep running, upload when the picture changes
"""
import argparse
import glob
import hashlib
import json
import os
import re
import socket
import sys
import time
import urllib.request
import uuid
from concurrent.futures import ThreadPoolExecutor

from render import render, save_gif

HERE = os.path.dirname(os.path.abspath(__file__))
CLAUDE = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(os.path.expanduser("~"), ".claude")
PROJECTS = os.path.join(CLAUDE, "projects")
ACTIVE = os.path.join(CLAUDE, "smalltv-active-session.json")   # written by hook.py
PREVIEW = os.path.join(HERE, "preview.gif")
LOG = os.path.join(HERE, "smalltv.log")

DEFAULTS = {
    "ip": "",                    # empty = look for the device on the local network
    "image_name": "claude.gif",
    "interval_seconds": 15,
    "context_window": 1000000,   # Claude Code does not write the window size anywhere
}


def load_config():
    cfg = dict(DEFAULTS)
    path = os.path.join(HERE, "config.json")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            cfg.update(json.load(f))
    return cfg


def load_prices():
    with open(os.path.join(HERE, "prices.json"), encoding="utf-8") as f:
        return json.load(f)["models"]


def log(*parts):
    line = time.strftime("%H:%M:%S ") + " ".join(str(p) for p in parts)
    try:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except OSError:
        pass
    if sys.stdout:               # None under pythonw
        print(line, flush=True)


# --- Which session, and how much it has used ---------------------------------

def active_transcript(max_age=6 * 3600):
    """Session that got the last prompt (hook.py), or else the newest transcript."""
    try:
        with open(ACTIVE, encoding="utf-8") as f:
            state = json.load(f)
        sid = state.get("session_id", "")
        if time.time() - state.get("ts", 0) < max_age and re.fullmatch(r"[\w-]+", sid):
            found = glob.glob(os.path.join(PROJECTS, "*", sid + ".jsonl"))
            if found:
                return found[0]
    except (OSError, ValueError):
        pass
    every = glob.glob(os.path.join(PROJECTS, "*", "*.jsonl"))
    return max(every, key=os.path.getmtime) if every else None


def price_for(prices, model, prompt_tokens):
    """[input, output, cache write 5m, cache write 1h, cache read] in USD per million."""
    keys = [k for k in prices if model and model.startswith(k)]
    if not keys:
        return None
    p = prices[max(keys, key=len)]
    if "long_prompt" in p and prompt_tokens > p["long_prompt"]["over_tokens"]:
        return p["long_prompt"]["usd"]
    return p["usd"]


def measure(path, prices, window):
    """Live context of the last call plus totals for the whole session."""
    calls, ctx, model, effort, ultra = {}, 0, None, None, False
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            is_assistant = '"assistant"' in line
            if not is_assistant:
                # Ultracode does not change the effort field, it leaves these marks.
                if '"ultra_effort_enter"' in line:
                    ultra = True
                elif '"ultra_effort_exit"' in line:
                    ultra = False
                continue
            try:
                o = json.loads(line)
            except ValueError:
                continue
            msg = o.get("message") or {}
            u = msg.get("usage") if isinstance(msg, dict) else None
            if o.get("type") != "assistant" or not u:
                continue
            inp, out = u.get("input_tokens") or 0, u.get("output_tokens") or 0
            write, read = u.get("cache_creation_input_tokens") or 0, u.get("cache_read_input_tokens") or 0
            if not inp + out + write + read:
                continue
            write1h = (u.get("cache_creation") or {}).get("ephemeral_1h_input_tokens") or 0
            # The same usage is repeated on every block of a reply: keep one per message id.
            calls[msg.get("id") or o.get("uuid")] = (
                msg.get("model"), (inp, out, write - write1h, write1h, read), u.get("speed") == "fast")
            ctx = inp + out + write + read
            model = msg.get("model") or model
            effort = o.get("perTurnEffort") or o.get("effort") or effort
    if not ctx:
        return None
    usd, total, unknown = 0.0, 0, False
    for mod, t, fast in calls.values():
        total += sum(t)
        p = price_for(prices, mod, t[0] + t[2] + t[3] + t[4])
        if p is None:
            unknown = True
        else:
            usd += (2 if fast else 1) * sum(n * c for n, c in zip(t, p)) / 1e6
    return {"model": model or "?", "effort": "ultracode" if ultra else (effort or "?"),
            "ctx": ctx, "window": window, "total": total, "usd": None if unknown else usd}


# --- The device --------------------------------------------------------------

def http(url, data=None, headers=None, timeout=3):
    # The device rejects some clients: plain User-Agent and no keep-alive.
    h = {"User-Agent": "curl/8", "Connection": "close", "Accept": "*/*", **(headers or {})}
    with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=h), timeout=timeout) as r:
        return r.read(4096)


def is_smalltv(ip):
    try:
        return ip if b"SmallTV" in http(f"http://{ip}/v.json") else None
    except Exception:
        return None


def local_ips():
    ips = set()
    try:
        ips.update(socket.gethostbyname_ex(socket.gethostname())[2])
    except OSError:
        pass
    try:                         # address of the default route; sends no packet
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("192.0.2.1", 9))
            ips.add(s.getsockname()[0])
    except OSError:
        pass
    return {i for i in ips if re.match(r"192\.168\.|10\.|172\.(1[6-9]|2\d|3[01])\.", i)}


def find_device():
    """Ask every address of the local /24 networks for /v.json."""
    nets = sorted({i.rsplit(".", 1)[0] for i in local_ips()})
    with ThreadPoolExecutor(64) as pool:
        hits = pool.map(is_smalltv, [f"{n}.{i}" for n in nets for i in range(1, 255)])
        return next((h for h in hits if h), None)


def upload(ip, path, name):
    with open(path, "rb") as f:
        data = f.read()
    b = uuid.uuid4().hex
    body = (f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="{name}"\r\n'
            "Content-Type: image/gif\r\n\r\n").encode() + data + f"\r\n--{b}--\r\n".encode()
    for attempt in range(3):     # the device sometimes drops the connection
        try:
            http(f"http://{ip}/doUpload?dir=/image/", body,
                 {"Content-Type": f"multipart/form-data; boundary={b}"}, timeout=20)
            return
        except OSError:
            if attempt == 2:
                raise
            time.sleep(2)


def setup(ip):
    """Keep our picture on screen, start in the picture app, and restart the device."""
    for query in ("i_i=99&gif_loop=999&autoplay=1", "theme=4"):      # theme 4 = 5.Picture
        if b"OK" not in http(f"http://{ip}/set?{query}", timeout=10):
            sys.exit(f"The device did not accept {query}")
    try:
        http(f"http://{ip}/set?reboot=1", timeout=5)
    except OSError:
        pass                     # it goes away while answering
    time.sleep(5)
    for _ in range(20):
        if is_smalltv(ip):
            return True
        time.sleep(2)
    return False


# --- Main loop ---------------------------------------------------------------

def draw(cfg, prices):
    path = active_transcript()
    m = measure(path, prices, cfg["context_window"]) if path else None
    if m:
        save_gif(render(m), PREVIEW)
    return m


def main():
    cfg = load_config()
    ap = argparse.ArgumentParser(description="Claude Code usage on a GeekMagic SmallTV PRO")
    ap.add_argument("--ip", default=cfg["ip"], help="device address; default: search the local network")
    ap.add_argument("--preview", action="store_true", help="write preview.gif and exit")
    ap.add_argument("--find", action="store_true", help="print the device address, model and firmware, and exit")
    ap.add_argument("--setup", action="store_true", help="first time: upload, open the picture app and restart the device")
    ap.add_argument("--once", action="store_true", help="upload once and exit")
    a = ap.parse_args()
    prices = load_prices()

    if a.find:
        ip = a.ip or find_device()
        if not ip:
            sys.exit("SmallTV not found. Try --ip with the address the device shows while it starts.")
        info = json.loads(http(f"http://{ip}/v.json"))
        print(ip, "|", info.get("m"), "|", info.get("v"))
        return

    if a.preview or a.once or a.setup:
        m = draw(cfg, prices)
        if not m:
            sys.exit(f"No Claude Code session with token usage found in {PROJECTS}")
        print(m)
        if a.once or a.setup:
            ip = a.ip or find_device()
            if not ip:
                sys.exit("SmallTV not found. Put its address in config.json or use --ip.")
            upload(ip, PREVIEW, cfg["image_name"])
            print("uploaded to", ip)
        if a.setup:
            print("restarting the device...")
            print("ready" if setup(ip) else "The device did not come back. Unplug it and plug it in again.")
        return

    ip, last, searched = a.ip, None, 0.0
    log("started")
    while True:
        try:
            m = draw(cfg, prices)
            with open(PREVIEW, "rb") as f:
                sha = hashlib.sha256(f.read()).hexdigest()
            # Every upload writes to the device flash: only send a picture that changed.
            if m and sha != last:
                if not a.ip and not (ip and is_smalltv(ip)) and time.time() - searched > 600:
                    searched, ip = time.time(), find_device()
                    log("device:", ip or "not found, next search in 10 min")
                if ip:
                    upload(ip, PREVIEW, cfg["image_name"])
                    last = sha
                    log("uploaded", m["model"], m["effort"], m["ctx"])
        except Exception as e:
            log("error", repr(e))
        time.sleep(cfg["interval_seconds"])


if __name__ == "__main__":
    main()
