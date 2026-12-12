#!/usr/bin/env python3
"""Resolve test-player names to Wikidata QIDs; prints football-ish candidates for manual check."""
import sys, time, urllib.parse
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from popularity_http import get_json
for n in sys.argv[1:]:
    u = "https://www.wikidata.org/w/api.php?" + urllib.parse.urlencode({
        "action": "wbsearchentities", "search": n, "language": "en", "format": "json", "limit": 8})
    res = get_json(u)["search"]
    print("##", n, flush=True)
    for r in res:
        d = (r.get("description") or "")
        if "foot" in d.lower() or "soccer" in d.lower():
            print("  ", r["id"], "|", r.get("label"), "|", d, flush=True)
    time.sleep(1.5)
