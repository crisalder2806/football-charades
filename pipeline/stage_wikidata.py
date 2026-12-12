"""Stage 1: Wikidata. Season -> club lists, per-club dated P54 stints, and (optionally) enwiki "Current squad" lists.

Cache layout (.cache/wikidata/):
  seasons.json     {league: {season_start_year: [club QIDs]}}   (manual club lists applied)
  clubs/<QID>.json {min_sl, fetched, players: {QID: {dob, tm: [ids], sl, stints: [[start, prec, end, prec], ...]}}}
  squads.json      current-season squads from Wikipedia (see fetch_squads)
Rule-independent: the stints are stored raw and the season rule is applied in the build stage.
"""
import re, time, json, urllib.parse
from datetime import date, datetime
import config
from lib import sparql, http_json, read_json, write_json, cache_path, log, qid_of

def seasons_path(): return cache_path("wikidata", "seasons.json")
def club_path(q): return cache_path("wikidata", "clubs", q + ".json")
def squads_path(): return cache_path("wikidata", "squads.json")

# ---------------------------------------------------------------- season rule
def in_season(start, sp, end, ep, y0):
    """Is a P54 stint [start, end] part of season y0 (= y0/y0+1)?  Rule "summer_sy" from research ticket 001, with the
    start and end handled independently:
      year-precision start Ys  -> a summer move: the stint covers seasons >= Ys
      year-precision end   Ye  -> a summer move: the stint covers seasons <= Ye-1
      both year-precision and Ys == Ye (short loan) -> season Ys-1 only
      no end -> still there
    Month/day precision dates are compared exactly with the 1 Jul .. 30 Jun season window."""
    sy = int(start[:4]); sp = int(sp)
    if end:
        ey = int(end[:4]); ep = int(ep)
        if sp <= 9 and ep <= 9 and ey == sy: return y0 == sy - 1
    ok_s = y0 >= sy if sp <= 9 else start[:10] <= f"{y0 + 1}-06-30"
    if not end: return ok_s
    ok_e = y0 <= ey - 1 if ep <= 9 else end[:10] >= f"{y0}-07-01"
    return ok_s and ok_e

# ---------------------------------------------------------------- seasons -> clubs
def discover_seasons():
    out = {}
    for lg, L in config.LEAGUES.items():
        rows = sparql(f"""SELECT ?s ?sLabel ?team WHERE {{ ?s wdt:P3450 wd:{L['wd']} .
            OPTIONAL {{ ?s wdt:P1923 ?team }} SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }} }}""")
        by = {}
        for r in rows:
            s = qid_of(r["s"]); m = re.match(r"^(\d{4})–\d{2}\b", r["sLabel"])
            if not re.search(L["label"], r["sLabel"]): continue      # wrongly tagged items (e.g. Segunda División)
            y = config.SEASON_ITEM_FIXES.get(s) or (int(m.group(1)) if m else None)
            if y is None or not config.FIRST_SEASON <= y <= config.LAST_SEASON: continue
            t = by.setdefault(y, set())
            if "team" in r: t.add(qid_of(r["team"]))
        out[lg] = {y: sorted(t) for y, t in by.items()}
        time.sleep(2)
    for (lg, y), teams in config.MANUAL_CLUBS.items():
        out.setdefault(lg, {})[y] = sorted(teams)
    for (lg, y), teams in config.EXTRA_CLUBS.items():
        out[lg][y] = sorted(set(out[lg].get(y, [])) | set(teams))
    for lg in config.LEAGUES:
        for y in range(config.FIRST_SEASON, config.LAST_SEASON + 1):
            n = len(out[lg].get(y, []))
            if n != 20: log(f"  WARN {lg} {y}/{(y + 1) % 100:02d}: {n} clubs, expected 20 -> fix with config.MANUAL_CLUBS / EXTRA_CLUBS")
    write_json(seasons_path(), {lg: {str(y): t for y, t in d.items()} for lg, d in out.items()})
    return out

def load_seasons():
    d = read_json(seasons_path())
    return {lg: {int(y): t for y, t in v.items()} for lg, v in d.items()} if d else None

# ---------------------------------------------------------------- per-club stints
CLUB_QUERY = """SELECT ?p ?dob ?tm ?sl ?start ?sp ?end ?ep WHERE {{
  ?p p:P54 ?st . ?st ps:P54 wd:{club} . ?p wdt:P106 wd:Q937857 .
  ?st pqv:P580 ?sv . ?sv wikibase:timeValue ?start ; wikibase:timePrecision ?sp .
  OPTIONAL {{ ?st pqv:P582 ?ev . ?ev wikibase:timeValue ?end ; wikibase:timePrecision ?ep }}
  OPTIONAL {{ ?p wdt:P569 ?dob }}
  OPTIONAL {{ ?p wdt:P2446 ?tm }}
  ?p wikibase:sitelinks ?sl . FILTER(?sl >= {min_sl})
}}"""

def fetch_club(club):
    players = {}
    for r in sparql(CLUB_QUERY.format(club=club, min_sl=config.MIN_SITELINKS)):
        q = qid_of(r["p"])
        d = players.setdefault(q, {"dob": "", "tm": set(), "sl": int(r["sl"]), "stints": set()})
        if r.get("dob") and (not d["dob"] or r["dob"][:10] < d["dob"]): d["dob"] = r["dob"][:10]
        if r.get("tm"): d["tm"].add(r["tm"])
        d["stints"].add((r["start"][:10], int(r["sp"]), (r.get("end") or "")[:10], int(r["ep"]) if r.get("ep") else 0))
    for d in players.values():
        d["tm"] = sorted(d["tm"]); d["stints"] = [list(s) for s in sorted(d["stints"])]
    return players

def stale(club, current_clubs, force):
    c = read_json(club_path(club))
    if c is None or force: return True
    if c["min_sl"] > config.MIN_SITELINKS: return True
    return club in current_clubs and (date.today() - date.fromisoformat(c["fetched"])).days >= config.WD_REFRESH_DAYS

# ---------------------------------------------------------------- Wikipedia current squads
def wp_api(params):
    return http_json("https://en.wikipedia.org/w/api.php?" + urllib.parse.urlencode({**params, "format": "json", "formatversion": 2}))

def fetch_squads(seasons):
    """enwiki 'Current squad' templates of the LAST_SEASON clubs, link targets resolved to QIDs. Returns the cache dict."""
    members, titles_by_club = {}, {}
    for lg in config.LEAGUES:
        clubs = seasons[lg].get(config.LAST_SEASON, [])
        vals = " ".join("wd:" + c for c in clubs)
        rows = sparql(f"""SELECT ?t ?title WHERE {{ VALUES ?t {{ {vals} }} ?a schema:about ?t ;
            schema:isPartOf <https://en.wikipedia.org/> ; schema:name ?title }}""")
        titles_by_club[lg] = {qid_of(r["t"]): r["title"] for r in rows}
        time.sleep(2)
    raw = {}   # lg -> [(link target or None, text)]
    for lg, titles in titles_by_club.items():
        raw[lg] = []
        for club, title in titles.items():
            wt = wp_api({"action": "parse", "page": title, "prop": "wikitext", "redirects": 1})["parse"]["wikitext"]
            n = 0
            for m in re.finditer(r"\{\{\s*(?:Football squad(?: player| start)?|Fs player)[^{}]*?\|\s*name\s*=\s*(\[\[[^\]]+\]\]|[^|}]+)", wt, flags=re.I):
                s = m.group(1).strip(); l = re.match(r"\[\[([^\]|]+)(?:\|([^\]]+))?\]\]", s)
                raw[lg].append(l.group(1) if l else None); n += 1
            log(f"  squad {lg} {title}: {n}")
            time.sleep(4)
    links = sorted({t for v in raw.values() for t in v if t})
    qid = {}
    for i in range(0, len(links), 50):
        d = wp_api({"action": "query", "prop": "pageprops", "ppprop": "wikibase_item", "titles": "|".join(links[i:i + 50]), "redirects": 1})["query"]
        norm = {n["from"]: n["to"] for n in d.get("normalized", [])}; red = {n["from"]: n["to"] for n in d.get("redirects", [])}
        pq = {p["title"]: p.get("pageprops", {}).get("wikibase_item") for p in d["pages"]}
        for t in links[i:i + 50]:
            x = norm.get(t, t); qid[t] = pq.get(red.get(x, x))
        time.sleep(1)
    members = {lg: sorted({qid[t] for t in v if t and qid.get(t)}) for lg, v in raw.items()}
    unresolved = sum(1 for v in raw.values() for t in v if not t or not qid.get(t))
    log(f"  squads: {sum(len(v) for v in members.values())} linked players, {unresolved} rows without article")
    return {"season": config.LAST_SEASON, "fetched": date.today().isoformat(), "members": members, "people": {}}

def people_info(qids):
    """dob / TM ids / total sitelinks for QIDs we have no club-file data for."""
    out = {}
    qids = sorted(qids)
    for i in range(0, len(qids), 300):
        vals = " ".join("wd:" + q for q in qids[i:i + 300])
        for r in sparql(f"""SELECT ?p ?dob ?tm ?sl WHERE {{ VALUES ?p {{ {vals} }} ?p wikibase:sitelinks ?sl .
            OPTIONAL {{ ?p wdt:P569 ?dob }} OPTIONAL {{ ?p wdt:P2446 ?tm }} }}"""):
            d = out.setdefault(qid_of(r["p"]), {"dob": "", "tm": set(), "sl": int(r["sl"])})
            if r.get("dob") and (not d["dob"] or r["dob"][:10] < d["dob"]): d["dob"] = r["dob"][:10]
            if r.get("tm"): d["tm"].add(r["tm"])
        time.sleep(2)
    return {q: {**d, "tm": sorted(d["tm"])} for q, d in out.items()}

# ---------------------------------------------------------------- driver
def run(force=False, **_):
    log("[wikidata] seasons -> clubs")
    seasons = discover_seasons()
    all_clubs = sorted({c for lg in seasons.values() for t in lg.values() for c in t})
    current = {c for lg in seasons.values() for c in lg.get(config.LAST_SEASON, [])} | \
              {c for lg in seasons.values() for c in lg.get(config.LAST_SEASON - 1, [])}
    todo = [c for c in all_clubs if stale(c, current, force)]
    log(f"[wikidata] {len(all_clubs)} clubs, {len(todo)} to fetch")
    for i, club in enumerate(todo, 1):
        t0 = time.time()
        players = fetch_club(club)
        write_json(club_path(club), {"min_sl": config.MIN_SITELINKS, "fetched": date.today().isoformat(), "players": players})
        log(f"  [{i}/{len(todo)}] {club}: {len(players)} players ({time.time() - t0:.0f}s)")
        time.sleep(3)
    if config.USE_WIKI_SQUADS:
        sq = read_json(squads_path())
        if force or sq is None or sq["season"] != config.LAST_SEASON or (date.today() - date.fromisoformat(sq["fetched"])).days >= config.WD_REFRESH_DAYS:
            log("[wikidata] current squads from Wikipedia")
            sq = fetch_squads(seasons)
            known = set()
            for c in all_clubs:
                known |= set(read_json(club_path(c))["players"])
            need = {q for v in sq["members"].values() for q in v} - known
            sq["people"] = people_info(need)
            write_json(squads_path(), sq)
        log(f"[wikidata] squads: {sum(len(v) for v in sq['members'].values())} members, {len(sq['people'])} not seen in club files")
