#!/usr/bin/env python3
import json, glob, os, re, sys
from typing import Any

def process_text(s: str) -> list[str]:
    # strip all whitespace/newlines before first visible character
    s = re.sub(r'^\s+', '', s, flags=re.MULTILINE)
    # split into lines, drop trailing empties
    lines = [ln.rstrip() for ln in s.splitlines()]
    # drop leading completely empty lines
    while lines and not lines[0].strip():
        lines.pop(0)
    return lines

def walk(x: Any) -> Any:
    if isinstance(x, dict):
        if "X-TIKA:content" in x and isinstance(x["X-TIKA:content"], str):
            x["X-TIKA:content"] = process_text(x["X-TIKA:content"])
        for k, v in list(x.items()):
            x[k] = walk(v)
    elif isinstance(x, list):
        return [walk(i) for i in x]
    return x

for path in glob.glob("*.json"):
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        data = walk(data)
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write("\n")
        os.replace(tmp, path)
        print(f"OK  {path}")
    except Exception as e:
        print(f"ERR {path}: {e}", file=sys.stderr)