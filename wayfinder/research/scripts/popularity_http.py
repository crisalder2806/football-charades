"""Tiny HTTP helper with Retry-After backoff. Generic UA, no personal info."""
import json, time, urllib.request, urllib.error
UA = "football-charades-research/0.1 (offline research script)"
def get_json(url, accept="application/json", timeout=120, tries=8):
    for i in range(tries):
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": accept})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (429, 503):
                wait = int(e.headers.get("Retry-After") or 15) + 1
                import sys; print('  429/503 wait', wait, url[:90], file=sys.stderr, flush=True)
                time.sleep(wait); continue
            if e.code == 404:
                return None
            raise
        except Exception:
            time.sleep(5 + i * 5)
    raise RuntimeError("giving up: " + url)
