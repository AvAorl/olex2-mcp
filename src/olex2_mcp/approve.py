import json
import re
import sys
import time

from .paths import state


def approve(key):
    if not re.fullmatch("[a-f0-9]{16}", key):
        raise ValueError("invalid ID")
    p = state() / "plans" / (key + ".json")
    raw = p.read_bytes()
    plan = json.loads(raw)
    if plan["expires"] <= time.time():
        raise ValueError("expired")
    print(json.dumps(plan, ensure_ascii=False, indent=2))
    if input("Approve this one calculation only. Type YES > ") != "YES":
        return
    if raw != p.read_bytes():
        raise ValueError("Changed")
    p.rename(p.with_suffix(".approved"))


if __name__ == "__main__":
    approve(sys.argv[1])
