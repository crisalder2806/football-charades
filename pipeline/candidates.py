"""Candidate players and their league-season membership, from the stage 1/2 caches."""
import collections
import config
from lib import read_json, log
import stage_wikidata as wd
import stage_transfermarkt as tm

def load():
    """Returns {qid: {dob, tm: [ids], sl_total}} for all players with total sitelinks >= MIN_SITELINKS."""
    seasons = wd.load_seasons()
    if not seasons: raise SystemExit("run stage `wikidata` first")
    people = {}
    def add(q, dob, tms, sl):
        p = people.setdefault(q, {"dob": "", "tm": set(), "sl_total": 0})
        if dob and (not p["dob"] or dob < p["dob"]): p["dob"] = dob
        p["tm"].update(tms); p["sl_total"] = max(p["sl_total"], sl)
    for c in sorted({c for lg in seasons.values() for t in lg.values() for c in t}):
        for q, d in read_json(wd.club_path(c))["players"].items(): add(q, d["dob"], d["tm"], d["sl"])
    sq = read_json(wd.squads_path())
    if sq:
        for q, d in sq["people"].items(): add(q, d["dob"], d["tm"], d["sl"])
    m = read_json(tm.tm2qid_path())
    if m:
        for t, d in m["map"].items():
            if d: add(d["qid"], d["dob"], [t], d["sl"])
    return {q: {**p, "tm": sorted(p["tm"])} for q, p in people.items() if p["sl_total"] >= config.MIN_SITELINKS}


def membership(seasons, quiet=False):
    """qid -> {league: set(season_start_year)} from Wikidata stints, Wikipedia squads and Transfermarkt minutes."""
    mem = collections.defaultdict(lambda: collections.defaultdict(set))
    clubs = {}
    for lg, by in seasons.items():
        for y, teams in by.items():
            for c in teams:
                if c not in clubs: clubs[c] = read_json(wd.club_path(c))["players"]
                for q, p in clubs[c].items():
                    for s, sp, e, ep in p["stints"]:
                        if wd.in_season(s, sp, e or None, ep, y):
                            mem[q][lg].add(y); break
    n_wd = sum(len(v) for d in mem.values() for v in d.values())
    sq = read_json(wd.squads_path()) if config.USE_WIKI_SQUADS else None
    if sq and sq["season"] == config.LAST_SEASON:
        for lg, qs in sq["members"].items():
            for q in qs: mem[q][lg].add(config.LAST_SEASON)
    n_sq = sum(len(v) for d in mem.values() for v in d.values()) - n_wd
    tm2q = tm.known_tm_map()
    res = read_json(tm.tm2qid_path()) or {"map": {}}
    for t, d in res["map"].items():
        if d and t not in tm2q: tm2q[t] = d["qid"]
    minutes = read_json(tm.minutes_path(), {})
    n_tm = 0
    for t, byl in minutes.items():
        q = tm2q.get(t)
        if not q: continue
        for lg, ys in byl.items():
            for y in ys:
                if config.FIRST_SEASON <= int(y) <= config.LAST_SEASON and int(y) not in mem[q][lg]:
                    mem[q][lg].add(int(y)); n_tm += 1
    if not quiet: log(f"[build] player-seasons: wikidata {n_wd}, + squads {n_sq}, + transfermarkt-only {n_tm}")
    return mem
