"""Build the football-charades player snapshot: Wikidata membership (all seasons) + Transfermarkt minutes (2012-2025, optional).
usage: python3 -I build_snapshot.py <tm_dir> <cache_dir> <out_dir>"""
import sys, os, re, json, gzip, csv, time, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wdlib import sparql
from wdseason import fetch_season_raw, apply_rule
TM, CACHE, OUT = sys.argv[1:4]
os.makedirs(CACHE, exist_ok=True); os.makedirs(OUT, exist_ok=True)
LEAGUES = {"PL": "Q9448", "LL": "Q324867"}        # P3450 targets: Premier League, La Liga
FIRST, LAST = 2000, 2026                            # season start years
SPECIAL = {"Q61686471": 2019}                       # mislabelled "2018-20 La Liga" == 2019-20

def discover(lg):
    out = {}
    for r in sparql(f"""SELECT ?s ?sLabel WHERE {{ ?s wdt:P3450 wd:{LEAGUES[lg]} . SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }} }}"""):
        q = r["s"].rsplit("/", 1)[-1]; m = re.match(r"^(\d{4})–\d{2}\b", r["sLabel"])
        if not re.search(r"Premier League|La Liga", r["sLabel"]): continue   # e.g. "2014-15 Segunda División" is wrongly tagged P3450=La Liga
        y = SPECIAL.get(q) or (int(m.group(1)) if m else None)
        if y and FIRST <= y <= LAST: out[y] = q
    return out

def manual_pl_teams():
    """PL 2025/26 and 2026/27 have no participant list in Wikidata -> derive from neighbours + manual patch."""
    labels = {}
    for s in ("Q116977381", "Q124371422"):        # 2023-24, 2024-25 participants
        for r in sparql(f"""SELECT ?t ?l WHERE {{ wd:{s} wdt:P1923 ?t . ?t rdfs:label ?l FILTER(lang(?l)="en") }}"""): labels[r["l"]] = r["t"].rsplit("/", 1)[-1]
    for r in sparql("""SELECT ?t ?l WHERE { ?t wdt:P118 wd:Q9448 ; wdt:P31 wd:Q476028 ; rdfs:label ?l FILTER(lang(?l)="en") }"""): labels[r["l"]] = r["t"].rsplit("/", 1)[-1]
    t2025 = ["Arsenal F.C.", "Aston Villa F.C.", "AFC Bournemouth", "Brentford F.C.", "Brighton & Hove Albion F.C.", "Burnley F.C.", "Chelsea F.C.", "Crystal Palace F.C.", "Everton F.C.", "Fulham F.C.", "Leeds United F.C.", "Liverpool F.C.", "Manchester City F.C.", "Manchester United F.C.", "Newcastle United F.C.", "Nottingham Forest F.C.", "Sunderland A.F.C.", "Tottenham Hotspur F.C.", "West Ham United F.C.", "Wolverhampton Wanderers F.C."]
    # 2026/27: P118 list (19 clubs, incl. promoted Coventry/Hull/Ipswich) + Chelsea (missing P118 in Wikidata) -> verify manually each summer
    t2026 = [l for l in labels if l in set(r for r in labels) and False]
    p118 = {r["l"] for r in sparql("""SELECT ?l WHERE { ?t wdt:P118 wd:Q9448 ; wdt:P31 wd:Q476028 ; rdfs:label ?l FILTER(lang(?l)="en") }""")}
    t2026 = sorted(p118 | {"Chelsea F.C."})
    res = {}
    for y, names in ((2025, t2025), (2026, t2026)):
        miss = [n for n in names if n not in labels]
        if miss: print("WARN unresolved club labels", y, miss)
        res[y] = [labels[n] for n in names if n in labels]
    return res

def load_or_fetch(lg, y, season, teams=None):
    f = f"{CACHE}/{lg}_{y}.json"
    if os.path.exists(f): raw = json.load(open(f))
    else:
        raw = fetch_season_raw(season, teams); json.dump(raw, open(f, "w"), ensure_ascii=False); time.sleep(3)
    return apply_rule(raw, y)

data = {}
for lg in LEAGUES:
    seasons = discover(lg); print(lg, "season items:", len(seasons), "missing:", [y for y in range(FIRST, LAST + 1) if y not in seasons])
    for y in range(FIRST, LAST + 1):
        teams = None
        if lg == "PL" and y in (2025, 2026):
            teams = manual_pl_teams()[y]
        elif y not in seasons: continue
        d = load_or_fetch(lg, y, seasons.get(y), teams)
        data[(lg, y)] = d; print(lg, y, len(d), "players", flush=True)

# Transfermarkt minutes (2012-2025)
comp = {"PL": "GB1", "LL": "ES1"}; gmap = {}
with gzip.open(f"{TM}/games.csv.gz", "rt", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        for lg, c in comp.items():
            if r["competition_id"] == c: gmap[r["game_id"]] = (lg, int(r["season"]))
mins = collections.Counter()
with gzip.open(f"{TM}/appearances.csv.gz", "rt", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        k = gmap.get(r["game_id"])
        if k: mins[(r["player_id"], k[0], k[1])] += int(r["minutes_played"] or 0)

players = {}
for (lg, y), d in data.items():
    for q, p in d.items():
        e = players.setdefault(q, {"id": q, "name": p["name"], "label": p["label"], "dob": p["dob"], "tm": p["tm_id"], "sl": p["sitelinks"], "seasons": []})
        m = mins.get((p["tm_id"], lg, y)) if p["tm_id"] else None
        e["seasons"].append({"lg": lg, "y": y, "clubs": p["clubs"], "min": m})
json.dump(players, open(f"{OUT}/snapshot_full.json", "w"), ensure_ascii=False, separators=(",", ":"))
with open(f"{OUT}/season_counts.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["league", "season", "wd_players", "wd_sitelinks>=10", "wd_sitelinks>=25", "wd_with_tm_id", "tm_appeared(>0min)"])
    for (lg, y), d in sorted(data.items()):
        tmp = sum(1 for p in d.values() if p["tm_id"] and mins.get((p["tm_id"], lg, y), 0) > 0)
        w.writerow([lg, f"{y}/{str(y+1)[2:]}", len(d), sum(p["sitelinks"] >= 10 for p in d.values()), sum(p["sitelinks"] >= 25 for p in d.values()), sum(1 for p in d.values() if p["tm_id"]), tmp if 2012 <= y <= 2025 else ""])
print("players total", len(players))
