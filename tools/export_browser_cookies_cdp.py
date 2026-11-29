"""Export YouTube/Google cookies from the running Devin Chrome session through CDP.

This is an operational evidence-access helper, not a credential-sharing tool.
It never prints cookie values and writes the Netscape cookie file outside the
repository by default. Use only for public evidence access; do not bypass age,
login, or permission restrictions.
"""
from __future__ import annotations

import argparse
import json
import time
import urllib.request
from pathlib import Path

import websocket


def ws_json(ws, message_id: int, method: str, params: dict | None = None) -> dict:
    ws.send(json.dumps({"id": message_id, "method": method, "params": params or {}}))
    while True:
        response = json.loads(ws.recv())
        if response.get("id") == message_id:
            return response


def browser_ws_url(cdp: str) -> str:
    return json.load(urllib.request.urlopen(cdp.rstrip("/") + "/json/version", timeout=10))["webSocketDebuggerUrl"]


def first_page_ws_url(cdp: str) -> str:
    rows = json.load(urllib.request.urlopen(cdp.rstrip("/") + "/json/list", timeout=10))
    page = next((row for row in rows if row.get("type") == "page"), None)
    if not page:
        raise RuntimeError("no Chrome page target found")
    return page["webSocketDebuggerUrl"]


def netscape_row(cookie: dict) -> str | None:
    domain = cookie.get("domain") or ""
    if not any(marker in domain for marker in ("youtube.com", "google.com", "googlevideo.com")):
        return None
    include_subdomains = "TRUE" if domain.startswith(".") else "FALSE"
    secure = "TRUE" if cookie.get("secure") else "FALSE"
    expires = int(cookie.get("expires") or 0)
    if expires < 0:
        expires = 0
    prefix = "#HttpOnly_" if cookie.get("httpOnly") else ""
    return "\t".join([
        prefix + domain,
        include_subdomains,
        cookie.get("path") or "/",
        secure,
        str(expires),
        cookie.get("name") or "",
        cookie.get("value") or "",
    ])


def export_cookies(output: Path, cdp: str, url: str | None = None, wait_seconds: float = 6.0) -> dict:
    if url:
        page_ws = websocket.create_connection(first_page_ws_url(cdp), timeout=10, suppress_origin=True)
        ws_json(page_ws, 1, "Page.enable")
        ws_json(page_ws, 2, "Page.navigate", {"url": url})
        page_ws.close()
        time.sleep(wait_seconds)

    browser_ws = websocket.create_connection(browser_ws_url(cdp), timeout=10, suppress_origin=True)
    response = ws_json(browser_ws, 1, "Storage.getCookies")
    browser_ws.close()
    cookies = ((response.get("result") or {}).get("cookies")) or []
    rows = [row for row in (netscape_row(cookie) for cookie in cookies) if row]
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("# Netscape HTTP Cookie File\n" + "\n".join(rows) + "\n", encoding="utf-8")
    return {
        "output": str(output),
        "cookie_rows_written": len(rows),
        "browser_cookie_count": len(cookies),
        "secret_values_printed": False,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="C:/Users/Administrator/evidence_tmp/youtube_cookies.txt")
    parser.add_argument("--cdp", default="http://localhost:29229")
    parser.add_argument("--url", default="", help="optional URL to open first so YouTube issues visitor/session cookies")
    parser.add_argument("--wait-seconds", type=float, default=6.0)
    args = parser.parse_args()
    result = export_cookies(Path(args.output), args.cdp, args.url or None, args.wait_seconds)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
