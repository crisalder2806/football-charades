"""Per season: how many players that actually appeared (Transfermarkt) are present in the Wikidata-derived snapshot."""
import sys, gzip, csv, json, collections
TM, SNAP = sys.argv[1], sys.argv[2]
comp = {"GB1": "PL", "ES1": "LL"}; g = {}
with gzip.open(f"{TM}/games.csv.gz", "rt", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        if r["competition_id"] in comp: g[r["game_id"]] = (comp[r["competition_id"]], int(r["season"]))
mins = collections.Counter()
with gzip.open(f"{TM}/appearances.csv.gz", "rt", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        k = g.get(r["game_id"])
        if k: mins[(k, r["player_id"])] += int(r["minutes_played"] or 0)
snap = json.load(open(SNAP)); have = set()
for p in snap.values():
    for s in p["seasons"]:
        if p["tm"]: have.add(((s["lg"], s["y"]), p["tm"]))
print("league season TM_appeared TM_regular(>=900min) WD_found_all WD_found_regular")
for lg in ("PL", "LL"):
    for y in range(2012, 2026):
        k = (lg, y); ap = [p for (kk, p), m in mins.items() if kk == k and m > 0]; rg = [p for (kk, p), m in mins.items() if kk == k and m >= 900]
        fa = sum((k, p) in have for p in ap); fr = sum((k, p) in have for p in rg)
        print(f"{lg} {y}/{str(y+1)[2:]} {len(ap)} {len(rg)} {fa} ({fa/len(ap):.0%}) {fr} ({fr/len(rg):.0%})")
