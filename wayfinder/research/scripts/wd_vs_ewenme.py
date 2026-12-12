import sys, csv, unicodedata, re
sys.path.insert(0, "/Users/vule/Code/charades/wayfinder/research/scripts")
from wdseason import fetch_season_raw, apply_rule
season, y0, csvpath = sys.argv[1], int(sys.argv[2]), sys.argv[3]
def norm(s): return re.sub(r"[^a-z ]", "", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower())
wd = apply_rule(fetch_season_raw(season), y0)
bydob = {}
for d in wd.values(): bydob.setdefault(d["dob"], []).append(d)
rows = list(csv.DictReader(open(csvpath, encoding="utf-8")))
hit = miss = 0; missing = []
for r in rows:
    toks = set(norm(r["player_name"]).split())
    cands = bydob.get(r["date_of_birth"], [])
    ok = any(toks & set(norm((c["name"] or "") + " " + (c["label"] or "")).split()) for c in cands)
    if ok: hit += 1
    else: miss += 1; missing.append(r["player_name"])
print(f"{csvpath}: TM squad {len(rows)} | WD strict {len(wd)} | TM squad found in WD: {hit} ({hit/len(rows):.0%})")
print("sample missing:", missing[:25])
