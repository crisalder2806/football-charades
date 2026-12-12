"""Stage 2: dcaribou/transfermarkt-datasets -> real league minutes per (TM player, league, season), then map TM ids to QIDs.

Downloads games.csv.gz + appearances.csv.gz into .cache/raw-tm/ (own directory; contains nothing else; only read with
`python3 -I`). Outputs:
  .cache/transfermarkt/minutes.json  {tm_id: {league: {season_start_year: minutes}}}
  .cache/transfermarkt/tm2qid.json   {min_sl, map: {tm_id: {qid, dob, sl} | null}}  (only ids that Wikidata club files don't already cover)
"""
import csv, gzip, os, time, urllib.request
from datetime import date
import config
from lib import sparql, read_json, write_json, cache_path, log, qid_of
import stage_wikidata as wd

def minutes_path(): return cache_path("transfermarkt", "minutes.json")
def tm2qid_path(): return cache_path("transfermarkt", "tm2qid.json")

def download(force=False):
    os.makedirs(config.TM_DIR, exist_ok=True)
    for name in config.TM_FILES:
        dest = os.path.join(config.TM_DIR, name)
        if os.path.exists(dest) and not force:
            continue
        log(f"[transfermarkt] downloading {name}")
        req = urllib.request.Request(f"{config.TM_BASE}/{name}", headers={"User-Agent": config.UA})
        with urllib.request.urlopen(req, timeout=300) as r, open(dest + ".part", "wb") as f:
            want = int(r.headers.get("Content-Length") or 0); got = 0
            while chunk := r.read(1 << 20):
                f.write(chunk); got += len(chunk)
        if want and got != want:
            raise RuntimeError(f"{name}: truncated download ({got}/{want} bytes)")
        os.replace(dest + ".part", dest)
        log(f"  {name}: {got / 1e6:.1f} MB")

def compute_minutes():
    comp = {L["tm"]: lg for lg, L in config.LEAGUES.items()}
    games = {}
    with gzip.open(os.path.join(config.TM_DIR, "games.csv.gz"), "rt", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            lg = comp.get(r["competition_id"])
            if lg: games[r["game_id"]] = (lg, int(r["season"]))
    out = {}
    with gzip.open(os.path.join(config.TM_DIR, "appearances.csv.gz"), "rt", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            k = games.get(r["game_id"])
            if not k: continue
            m = int(r["minutes_played"] or 0)
            if m <= 0: continue
            d = out.setdefault(r["player_id"], {}).setdefault(k[0], {})
            d[str(k[1])] = d.get(str(k[1]), 0) + m
    return out

def known_tm_map():
    """tm_id -> qid from the Wikidata club files and squad extras (bigger sitelinks wins on conflicts)."""
    best = {}
    def add(q, d):
        for t in d["tm"]:
            if t not in best or d["sl"] > best[t][1]: best[t] = (q, d["sl"])
    seasons = wd.load_seasons() or {}
    for c in sorted({c for lg in seasons.values() for t in lg.values() for c in t}):
        f = read_json(wd.club_path(c))
        for q, d in (f or {"players": {}})["players"].items(): add(q, d)
    sq = read_json(wd.squads_path())
    for q, d in (sq or {"people": {}})["people"].items(): add(q, d)
    return {t: q for t, (q, _) in best.items()}

def resolve(tm_ids, force=False):
    cur = read_json(tm2qid_path())
    if cur is None or force or cur["min_sl"] > config.MIN_SITELINKS: cur = {"min_sl": config.MIN_SITELINKS, "map": {}}
    todo = sorted(t for t in tm_ids if t not in cur["map"])
    log(f"[transfermarkt] resolving {len(todo)} TM ids not covered by club files")
    for i in range(0, len(todo), 250):
        chunk = todo[i:i + 250]
        vals = " ".join('"%s"' % t for t in chunk)
        found = {}
        for r in sparql(f"""SELECT ?tm ?p ?dob ?sl WHERE {{ VALUES ?tm {{ {vals} }} ?p wdt:P2446 ?tm .
            ?p wikibase:sitelinks ?sl . FILTER(?sl >= {config.MIN_SITELINKS}) OPTIONAL {{ ?p wdt:P569 ?dob }} }}"""):
            d = {"qid": qid_of(r["p"]), "dob": (r.get("dob") or "")[:10], "sl": int(r["sl"])}
            if r["tm"] not in found or d["sl"] > found[r["tm"]]["sl"]: found[r["tm"]] = d
        for t in chunk: cur["map"][t] = found.get(t)
        write_json(tm2qid_path(), cur)
        log(f"  {min(i + 250, len(todo))}/{len(todo)}")
        time.sleep(3)
    return cur["map"]

def run(force=False, **_):
    download()
    if force or read_json(minutes_path()) is None:
        log("[transfermarkt] reading appearances")
        minutes = compute_minutes()
        write_json(minutes_path(), minutes)
    else:
        minutes = read_json(minutes_path())
    seasons = sorted({y for d in minutes.values() for l in d.values() for y in l})
    log(f"[transfermarkt] {len(minutes)} players with league minutes, seasons {seasons[0]}..{seasons[-1]}")
    unknown = set(minutes) - set(known_tm_map())
    mp = resolve(unknown, force)
    log(f"[transfermarkt] new QIDs from TM only: {sum(1 for t in unknown if mp.get(t))}, unresolved/below sitelink floor: {sum(1 for t in unknown if not mp.get(t))}")
