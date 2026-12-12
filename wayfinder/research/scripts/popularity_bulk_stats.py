#!/usr/bin/env python3
"""Distribution of Wikipedia sitelinks over Wikidata footballers with P54 membership in a PL / La Liga club.
Get input first:  ./popularity_sparql_both.sh popularity_both.rq both_raw.json   (one WDQS request, ~15 s; WDQS limit seen: 1 req/min)
usage: popularity_bulk_stats.py both_raw.json"""
import json, sys, collections, statistics
d = json.load(open(sys.argv[1]))["results"]["bindings"]
P = {}
for r in d:
    q = r["p"]["value"].rsplit("/", 1)[-1]
    e = P.setdefault(q, {"sl": int(r["sl"]["value"]), "y0": None, "y1": None, "tm": r.get("tmid", {}).get("value"), "fb": r.get("fbid", {}).get("value"), "lg": set()})
    e["lg"].add(r["league"]["value"].rsplit("/", 1)[-1])
    for k in ("y0", "y1"):
        if k in r:
            v = int(float(r[k]["value"])); e[k] = v if e[k] is None else (min if k == "y0" else max)(e[k], v)
print("players", len(P), "| undated", sum(1 for e in P.values() if not (e["y0"] or e["y1"])))
print("TM id coverage %.0f%%, FBref %.0f%%" % (100*sum(1 for e in P.values() if e["tm"])/len(P), 100*sum(1 for e in P.values() if e["fb"])/len(P)))
active = lambda e: (e["y1"] and e["y1"] >= 2000) or (e["y1"] is None and e["y0"] and e["y0"] >= 1996)
A = [e for e in P.values() if active(e)]
v = sorted((e["sl"] for e in A), reverse=True)
print("dated, active 2000+:", len(A))
for n in (100, 200, 300, 500, 750, 1000, 1500, 2000, 3000): print("  top %d: sitelinks >= %d" % (n, v[n-1]))
by = collections.defaultdict(list)
for e in A: by[((e["y1"] or 2026)//5)*5].append(e["sl"])
print("last-year-in-league bucket | n | median sitelinks | share >=60")
for k in sorted(by):
    if k < 2030: print(" ", k, len(by[k]), statistics.median(by[k]), "%.1f%%" % (100*sum(1 for x in by[k] if x >= 60)/len(by[k])))
