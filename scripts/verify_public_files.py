"""Check anonymous access to all four rubric links, including their exact contents."""

from pathlib import Path

import requests

repo = "Yassiine20/xrwvm-fullstack_developer_capstone"
for path in [
    "README.md",
    "server/frontend/static/About.html",
    "server/frontend/static/Contact.html",
    "server/frontend/src/components/Register/Register.jsx",
]:
    url = f"https://github.com/{repo}/blob/main/{path}"
    page = requests.get(url, timeout=45)
    page.raise_for_status()
    raw = requests.get(
        f"https://raw.githubusercontent.com/{repo}/main/{path}", timeout=45
    )
    raw.raise_for_status()
    if page.url != url or raw.content != Path(path).read_bytes():
        raise SystemExit(f"Public file missing or differs from checkout: {url}")
    print(page.status_code, url, "contents match")
