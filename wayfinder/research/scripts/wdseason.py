"""Fetch season membership for one league-season item from Wikidata (P54 strict rule)."""
import sys, re
sys.path.insert(0, "/Users/vule/Code/charades/wayfinder/research/scripts")
from wdlib import sparql

QUERY = """
SELECT ?p ?pLabel ?title ?dob ?tm ?sl ?teamLabel ?start ?sp ?end ?ep WHERE {{
  {teams}
  ?p p:P54 ?st . ?st ps:P54 ?team . ?p wdt:P106 wd:Q937857 .
  ?st pqv:P580 ?sv . ?sv wikibase:timeValue ?start ; wikibase:timePrecision ?sp .
  OPTIONAL {{ ?st pqv:P582 ?ev . ?ev wikibase:timeValue ?end ; wikibase:timePrecision ?ep }}
  OPTIONAL {{ ?p wdt:P569 ?dob }}
  OPTIONAL {{ ?p wdt:P2446 ?tm }}
  OPTIONAL {{ ?art schema:about ?p ; schema:isPartOf <https://en.wikipedia.org/> ; schema:name ?title }}
  ?p wikibase:sitelinks ?sl .
  SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }}
}}"""

import os
MODE = os.environ.get("WD_RULE", "summer_sy")   # lenient | summer | summer_sy

def in_season(r, y0):
    """Season y0 = y0/y0+1. Year-precision dates are ambiguous (summer or January?). Variants:
    lenient    : stay [Ys,Ye] covers seasons whose END year is in [Ys,Ye] (over-includes 1 season at the start for summer joiners)
    summer     : assume summer moves: covers seasons y0 in [Ys, Ye-1]
    summer_sy  : like summer, but a stay with Ys==Ye (short loan) covers season Ys-1 (ends in Ys)"""
    s, sp = r["start"], int(r["sp"])
    sy = int(s[:4]); e = r.get("end"); ep = int(r["ep"]) if e else None; ey = int(e[:4]) if e else None
    if sp <= 9 and (e is None or ep <= 9) and MODE != "lenient":
        if e is None: return sy <= y0
        if ey == sy and MODE == "summer_sy": return y0 == sy - 1
        return sy <= y0 <= ey - 1
    ok_s = sy <= y0 + 1 if sp <= 9 else s[:10] <= f"{y0+1}-06-30"
    if e is None: return ok_s
    ok_e = ey >= y0 + 1 if ep <= 9 else e[:10] >= f"{y0}-07-01"
    return ok_s and ok_e

def display_name(r):
    t = r.get("title")
    if t: return re.sub(r"\s*\([^)]*\)$", "", t)
    return r.get("pLabel")

def fetch_season_raw(season, team_qids=None):
    """season: Wikidata season item (participants via P1923) or None; team_qids: explicit club list override.
    Returns rule-independent data (stints per player) so the in_season rule can be changed without re-querying."""
    if team_qids:
        teams = "VALUES ?team { " + " ".join("wd:" + t for t in team_qids) + " }"
    else:
        teams = f"wd:{season} wdt:P1923 ?team ."
    out = {}
    for r in sparql(QUERY.format(teams=teams)):
        q = r["p"].rsplit("/", 1)[-1]
        d = out.setdefault(q, {"qid": q, "name": display_name(r), "label": r.get("pLabel"), "dob": (r.get("dob") or "")[:10],
                               "tm_id": r.get("tm"), "sitelinks": int(r["sl"]), "stints": set()})
        d["stints"].add((r["teamLabel"], r["start"][:10], r["sp"], (r.get("end") or "")[:10], r.get("ep") or ""))
    for d in out.values(): d["stints"] = sorted(d["stints"])
    return out

def apply_rule(raw, y0):
    out = {}
    for q, d in raw.items():
        clubs = sorted({t for t, s, sp, e, ep in d["stints"]
                        if in_season({"start": s, "sp": sp, **({"end": e, "ep": ep} if e else {})}, y0)})
        if clubs: out[q] = {**{k: v for k, v in d.items() if k != "stints"}, "clubs": clubs}
    return out
