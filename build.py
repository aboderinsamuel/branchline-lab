import json
import os
import re
from html import escape
from pathlib import Path

def render(data, revision):
    if set(data) != {"service", "status", "message"}:
        raise ValueError("Expected service, status and message")
    state = data["status"]
    if state not in ("online", "maintenance", "outage"):
        raise ValueError("Invalid status. Choose online, maintenance or outage")
    for key in ("service", "message"):
        if not isinstance(data[key], str) or not data[key].strip():
            raise ValueError(key + " cannot be empty")
    if not re.fullmatch("[0-9a-f]{40}", revision):
        raise ValueError("Expected a 40-character commit ID")
    service = escape(data["service"])
    message = escape(data["message"])
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{service} | Branchline</title>
<style>
*{{box-sizing:border-box}}
body{{margin:0;background:#eff2ed;color:#113833;font:18px/1.55 system-ui;
display:grid;min-height:100vh;place-items:center}}
main{{width:min(92%,680px);background:white;border-radius:24px;
padding:clamp(24px,6vw,58px);box-shadow:0 16px 60px #17332e12}}
header,footer{{font:bold 12px/1.7 monospace;letter-spacing:1px;overflow-wrap:anywhere}}
header{{border-bottom:1px solid #cddbd5;padding-bottom:24px}}
h1{{font:clamp(34px,7vw,62px) Georgia;margin:42px 0 20px;overflow-wrap:anywhere}}
strong{{display:inline-block;padding:6px 16px;border-radius:32px;text-transform:capitalize}}
.online{{color:#075d44;background:#d3f7da}}
.maintenance{{color:#784400;background:#fff1bf}}
.outage{{background:#ffd9db;color:#912535}}
p{{overflow-wrap:anywhere}}footer{{margin-top:50px;color:#46645c}}
</style></head><body><main>
<header>BRANCHLINE / DEMO LIBRARY</header>
<h1>{service}</h1>
<strong class="{state}">{state}</strong>
<p>{message}</p>
<footer>RELEASE {revision[:8]} / MANUAL STATUS UPDATE</footer>
<!-- release={revision} -->
</main></body></html>"""

if __name__ == "__main__":
    data = json.loads(Path("status.json").read_text(encoding="utf-8-sig"))
    page = render(data, os.environ.get("GITHUB_SHA", "0"*40))
    Path("site").mkdir(exist_ok=True)
    Path("site/index.html").write_text(page, encoding="utf-8")
