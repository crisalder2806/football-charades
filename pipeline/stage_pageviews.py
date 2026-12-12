"""Stage 4: English Wikipedia pageviews (last 12 full months, all-access, user) for players with sitelinks_wp >= PV_MIN_SITELINKS.

Resumable: .cache/pageviews.json {qid: {title, window, views}} is saved every few calls, and cached players are skipped.
Players are fetched in descending sitelink order, so an interrupted run still covers the most famous first.
The Wikimedia API throttles hard (~0.2 calls/s sustained): 429 is answered by sleeping Retry-After and slowing down.
"""
import json, time, urllib.parse, urllib.request, urllib.error
from datetime import date, timedelta
import config
from lib import read_json, write_json, cache_path, log
import stage_entities as ent
import stage_wikidata as wd

BASE_DELAY, MAX_DELAY = 1.0, 8.0

def path(): return cache_path("pageviews.json")

def window(today=None):
    """Last 12 full calendar months as (start, end) YYYYMMDD strings."""
    today = today or date.today()
    end = today.replace(day=1) - timedelta(days=1)
    y, m = end.year - 1, end.month + 1
    if m == 13: y, m = end.year, 1
    return date(y, m, 1).strftime("%Y%m%d"), end.strftime("%Y%m%d")

def fetch_views(title, start, end):
    """Total views, or None if the article has no data (404)."""
    url = ("https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/%s/monthly/%s/%s"
           % (urllib.parse.quote(title.replace(" ", "_"), safe=""), start, end))
    req = urllib.request.Request(url, headers={"User-Agent": config.UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return sum(i["views"] for i in json.loads(r.read().decode("utf-8"))["items"])

def targets():
    e = read_json(ent.path())
    if not e: raise SystemExit("run stage `entities` first")
    import candidates
    cand = candidates.load()
    members = candidates.membership(wd.load_seasons(), quiet=True)   # only players that end up in the output
    t = [(q, v["enwiki"], v["sl_wp"]) for q, v in e.items() if q in cand and q in members and v["enwiki"] and v["sl_wp"] >= config.PV_MIN_SITELINKS]
    return sorted(t, key=lambda x: (-x[2], x[0]))

def run(limit=None, refresh=False, **_):
    start, end = window(); win = f"{start}-{end}"
    cache = read_json(path(), {})
    all_targets = targets()
    todo = [(q, t, s) for q, t, s in all_targets if q not in cache or (refresh and cache[q]["window"] != win)]
    total = len(all_targets)
    if limit: todo = todo[:limit]
    log(f"[pageviews] window {win}; {total} players with sitelinks_wp >= {config.PV_MIN_SITELINKS}; {sum(1 for q, _, _ in all_targets if q in cache)} cached; fetching {len(todo)}")
    delay, ok_streak, fails, t0, done = BASE_DELAY, 0, 0, time.time(), 0
    try:
        for q, title, sl in todo:
            while True:
                try:
                    v = fetch_views(title, start, end); break
                except urllib.error.HTTPError as e:
                    if e.code == 404: v = None; break
                    if e.code in (429, 503):
                        wait = int(e.headers.get("Retry-After") or 30) + 1
                        delay = min(delay * 1.5, MAX_DELAY); ok_streak = 0
                        log(f"  HTTP {e.code}: sleeping {wait}s, delay now {delay:.1f}s")
                        time.sleep(wait); continue
                    fails += 1; log(f"  HTTP {e.code} for {title}"); v = -1; break
                except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
                    fails += 1; log(f"  network error for {title}: {e}"); time.sleep(10); v = -1; break
            if v == -1:
                if fails >= 10: log("too many errors, stopping"); break
                continue
            cache[q] = {"title": title, "window": win, "views": v or 0}
            done += 1; ok_streak += 1
            if ok_streak >= 20: delay = max(BASE_DELAY, delay * 0.9); ok_streak = 0
            if done % 10 == 0: write_json(path(), cache)
            if done % 25 == 0:
                rate = done / (time.time() - t0)
                log(f"  {done}/{len(todo)} ({rate:.2f}/s, ETA {(len(todo) - done) / rate / 60:.0f} min)")
            time.sleep(delay)
    finally:
        write_json(path(), cache)
    log(f"[pageviews] done this run: {done}; cached total: {len(cache)}")
