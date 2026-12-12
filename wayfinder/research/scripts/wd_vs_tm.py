"""Evaluate Wikidata P54-based season membership against Transfermarkt appearances (2012+ overlap)."""
import sys, gzip, csv, collections, datetime
sys.path.insert(0, "/Users/vule/Code/charades/wayfinder/research/scripts")
from wdlib import sparql
TM = sys.argv[1]; comp = sys.argv[2]; season_qid = sys.argv[3]; y0 = int(sys.argv[4])
games = {}
with gzip.open(f"{TM}/games.csv.gz", "rt", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        if r["competition_id"] == comp and r["season"] == str(y0): games[r["game_id"]] = 1
mins = collections.Counter(); apps = collections.Counter()
with gzip.open(f"{TM}/appearances.csv.gz", "rt", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        if r["game_id"] in games:
            mins[r["player_id"]] += int(r["minutes_played"] or 0); apps[r["player_id"]] += 1
print("TM players with appearances:", len(apps), " regulars(>=900min):", sum(1 for v in mins.values() if v >= 900))
# Wikidata season membership
q = f"""
SELECT ?p ?team ?start ?sp ?end ?ep ?tm WHERE {{
  wd:{season_qid} wdt:P1923 ?team .
  ?p p:P54 ?st . ?st ps:P54 ?team . ?p wdt:P106 wd:Q937857 .
  ?st pqv:P580 ?sv . ?sv wikibase:timeValue ?start ; wikibase:timePrecision ?sp .
  OPTIONAL {{ ?st pqv:P582 ?ev . ?ev wikibase:timeValue ?end ; wikibase:timePrecision ?ep }}
  OPTIONAL {{ ?p wdt:P2446 ?tm }}
}}"""
rows = sparql(q)
from wdseason import in_season
rows = [r for r in rows if in_season(r, y0)]
wd = {r["p"] for r in rows}; wd_tm = {r["tm"] for r in rows if "tm" in r}
print("WD strict players:", len(wd), " of which have TM id:", len(wd_tm))
reg = {p for p, m in mins.items() if m >= 900}; any_ = set(apps)
# need TM->QID for TM players lacking in wd_tm: lookup via P2446 VALUES
def tm_to_qid(ids):
    ids = list(ids); out = {}
    for i in range(0, len(ids), 400):
        vals = " ".join(f'"{x}"' for x in ids[i:i+400])
        for r in sparql(f"SELECT ?p ?tm WHERE {{ VALUES ?tm {{ {vals} }} ?p wdt:P2446 ?tm }}"): out[r["tm"]] = r["p"]
    return out
m = tm_to_qid(any_)
print("TM players (any appearance) with QID:", len(m), "/", len(any_), "| regulars with QID:", sum(1 for p in reg if p in m), "/", len(reg))
hit_reg = sum(1 for p in reg if p in wd_tm); hit_any = sum(1 for p in any_ if p in wd_tm)
print(f"recall of WD-strict vs TM regulars: {hit_reg}/{len(reg)} = {hit_reg/len(reg):.0%};  vs all appearing: {hit_any}/{len(any_)} = {hit_any/len(any_):.0%}")
# precision: WD-strict players with TM id who have no appearance in that league/season
noapp = [t for t in wd_tm if t not in any_]
print("WD-strict w/ TM id but no appearance that season:", len(noapp), f"({len(noapp)/max(1,len(wd_tm)):.0%})")
