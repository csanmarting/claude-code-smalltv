"""Claude Code UserPromptSubmit hook: remembers which session got the last prompt."""
import json
import os
import sys
import time

try:
    sid = json.load(sys.stdin).get("session_id")
    if sid:
        base = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(os.path.expanduser("~"), ".claude")
        with open(os.path.join(base, "smalltv-active-session.json"), "w", encoding="utf-8") as f:
            json.dump({"session_id": sid, "ts": int(time.time())}, f)
except Exception:
    pass                         # never get in the way of the prompt
