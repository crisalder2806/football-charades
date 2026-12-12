"""Does including P54 statements with NO start/end qualifiers (open-ended) lift recall for recent seasons?  usage: TMdir comp teamsQIDs... """
import sys, gzip, csv, collections, json
sys.path.insert(0, "/Users/vule/Code/charades/wayfinder/research/scripts")
from wdlib import sparql
from wdseason import in_season
TM, comp, y0 = sys.argv[1], sys.argv[2], int(sys.argv[3]); cache = sys.argv[4]
lg = {"GB1": "PL", "ES1": "LL"}[comp]
games = {}
with gzip.open(f"{TM}/games.csv.gz", "rt", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        if r["competition_id"] == comp and r["season"] == str(y0): games[r["game_id"]] = 1
mins = collections.Counter()
with gzip.open(f"{TM}/appearances.csv.gz", "rt", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        if r["game_id"] in games: mins[r["player_id"]] += int(r["minutes_played"] or 0)
season = {"PL": "Q132674557", "LL": "Q134006053"}[lg]
if lg == "PL":   # no participants in WD for 25/26 -> use P118 clubs list fallback from the 2024-25 season + promoted
    tq = "wd:Q124371422 wdt:P1923 ?team ."
else: tq = f"wd:{season} wdt:P1923 ?team ."
q = f"""SELECT ?p ?tm ?start ?sp ?end ?ep WHERE {{ {tq}
 ?p p:P54 ?st . ?st ps:P54 ?team . ?p wdt:P106 wd:Q937857 . ?p wdt:P2446 ?tm .
 OPTIONAL {{ ?st pqv:P580 ?sv . ?sv wikibase:timeValue ?start ; wikibase:timePrecision ?sp }}
 OPTIONAL {{ ?st pqv:P582 ?ev . ?ev wikibase:timeValue ?end ; wikibase:timePrecision ?ep }} }}"""
rows = sparql(q)
strict = {r["tm"] for r in rows if "start" in r and in_season(r, y0)}
relaxed = strict | {r["tm"] for r in rows if "start" not in r and "end" not in r}
reg = {p for p, m in mins.items() if m >= 900}
print(comp, y0, "regulars", len(reg), "strict", len(reg & strict), "relaxed(+no-qualifier open-ended)", len(reg & relaxed), "| total set sizes", len(strict), len(relaxed))
