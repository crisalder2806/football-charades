"""Stage 5: build out/players.json from the caches (offline; no network).

{"v":1,"generated":"YYYY-MM-DD","leagues":{"PL":"Premier League",...},
 "players":[{"id":"Q39444","n":"Ronaldinho","s":12.4,"t":{"LL":[2003,2004]}}, ...]}   sorted by score, descending
"""
import csv, json, math, os, re, collections
import config
from lib import read_json, write_json, cache_path, log
import stage_entities as ent
import stage_pageviews as pv
import candidates
import stage_wikidata as wd

def load_name_overrides():
    out = {}
    if os.path.exists(config.NAMES_CSV):
        with open(config.NAMES_CSV, encoding="utf-8", newline="") as f:
            rows = (l for l in f if l.strip() and not l.lstrip().startswith("#"))
            for r in csv.DictReader(rows):
                if r.get("qid") and r.get("name"): out[r["qid"].strip()] = r["name"].strip()
    return out

def strip_paren(title): return re.sub(r"\s*\([^)]*\)\s*$", "", title).strip()

def run(**_):
    seasons = wd.load_seasons()
    cand = candidates.load()
    entities = read_json(ent.path())
    if not entities: raise SystemExit("run stage `entities` first")
    views = read_json(pv.path(), {})
    overrides = load_name_overrides()
    mem = candidates.membership(seasons)

    rows, skipped = [], collections.Counter()
    for q, m in mem.items():
        if q not in cand: skipped["below_sitelinks_or_unknown"] += 1; continue
        e = entities.get(q)
        if not e or e["sl_wp"] < config.MIN_SITELINKS: skipped["sl_wp<min"] += 1; continue
        name = overrides.get(q) or (strip_paren(e["enwiki"]) if e["enwiki"] else None) or e["label"]
        if not name: skipped["no_name"] += 1; continue
        v = views.get(q)
        pvn = v["views"] if v and e["sl_wp"] >= config.PV_MIN_SITELINKS else 1
        score = round(config.SL_WEIGHT * math.log10(e["sl_wp"]) + math.log10(max(pvn, 1)), 2)
        rows.append({"id": q, "n": name, "s": score, "t": {lg: sorted(ys) for lg, ys in sorted(m.items()) if ys},
                     "_dob": cand[q]["dob"], "_pv": v is not None})
    # display-name collisions -> append birth year; if that still collides, the QID
    def groups():
        g = collections.defaultdict(list)
        for r in rows: g[r["n"]].append(r)
        return [(n, v) for n, v in g.items() if len(v) > 1]
    nodob = 0
    for name, grp in groups():
        for r in grp:
            if r["_dob"]: r["n"] = f"{name} ({r['_dob'][:4]})"
            else: nodob += 1
    for name, grp in groups():
        if all(r["_dob"] for r in grp):
            for r in grp: r["n"] = f"{name[:-1]}, {r['id']})"
    rows.sort(key=lambda r: (-r["s"], r["n"], r["id"]))
    out = {"v": config.SCHEMA_VERSION, "generated": config.TODAY.isoformat(),
           "leagues": {lg: L["name"] for lg, L in config.LEAGUES.items()},
           "players": [{k: r[k] for k in ("id", "n", "s", "t")} for r in rows]}
    os.makedirs(config.OUT_DIR, exist_ok=True)
    write_json(config.OUT_FILE, out)

    need_pv = [r for r in rows if entities[r["id"]]["sl_wp"] >= config.PV_MIN_SITELINKS]
    log(f"[build] wrote {config.OUT_FILE}: {len(rows)} players; dropped {dict(skipped)}")
    log(f"[build] pageviews cached for {sum(1 for r in need_pv if r['_pv'])}/{len(need_pv)} players with sitelinks_wp >= {config.PV_MIN_SITELINKS} (others use pv=1)")
    log(f"[build] colliding players without a birth date (left bare): {nodob}")
