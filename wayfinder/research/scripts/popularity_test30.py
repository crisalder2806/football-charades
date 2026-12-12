#!/usr/bin/env python3
"""Fetch Wikidata sitelinks/claims + Wikipedia pageviews for the ~40 test players.
usage: popularity_test30.py OUT.json
Cached per-article pageviews in OUT.pv.json so reruns are cheap."""
import sys, json, os, time, urllib.parse
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from popularity_http import get_json

PLAYERS = {  # name: (QID, group)
 "Thierry Henry":("Q45901","famous"), "Frank Lampard":("Q41533","famous"), "Xavi":("Q17500","famous"),
 "Lionel Messi":("Q615","famous"), "Mohamed Salah":("Q1354960","famous"), "Erling Haaland":("Q28967995","famous"),
 "Pedri":("Q66606355","famous"), "Raúl":("Q11576","famous"), "Jerzy Dudek":("Q190651","mid"),
 "Cristiano Ronaldo":("Q11571","famous"), "David Beckham":("Q10520","famous"), "Zinedine Zidane":("Q1835","famous"),
 "Wayne Rooney":("Q266613","famous"), "Steven Gerrard":("Q459830","famous"), "Andrés Iniesta":("Q43729","famous"),
 "Iker Casillas":("Q11584","famous"), "Vinícius Júnior":("Q28973866","famous"), "Kevin De Bruyne":("Q357984","famous"),
 "Son Heung-min":("Q439722","famous"), "Ronaldinho":("Q39444","famous"), "Ronaldo (R9)":("Q529207","famous"),
 "Michael Owen":("Q128829","mid"), "Fernando Torres":("Q42731","famous"), "Dimitar Berbatov":("Q170235","mid"),
 "Santi Cazorla":("Q185225","mid"), "Joaquín":("Q294204","mid"), "Gaizka Mendieta":("Q295410","mid"),
 "Kieran Trippier":("Q1083432","mid"), "Cesc Fàbregas":("Q17499","famous"), "Robbie Fowler":("Q206548","mid"),
 "Dean Kiely":("Q733766","obscure-old"), "Michael Ricketts":("Q3206955","obscure-old"), "Ricardo Fuller":("Q438051","obscure-old"),
 "Jlloyd Samuel":("Q281713","obscure-old"), "Aitor Ocio":("Q410912","obscure-old"), "Ben Thatcher":("Q816620","obscure-old"),
 "Vitaly Janelt":("Q26212017","obscure-now"), "Jack Stephens":("Q6115352","obscure-now"), "Max Aarons":("Q56641599","obscure-now"),
 "Jon Moncayola":("Q66528894","obscure-now"),
}
NOT_WP = {"commonswiki","specieswiki","wikidatawiki","metawiki","mediawikiwiki","sourceswiki","incubatorwiki","outreachwiki","foundationwiki","wikimaniawiki","testwiki","test2wiki","strategywiki","nostalgiawiki","wikifunctionswiki","betawikiversity","donatewiki","loginwiki","usabilitywiki","votewiki","labswiki","tenwiki","vecwikt"}
def is_wp(k): return k.endswith("wiki") and k not in NOT_WP

out = sys.argv[1]
ids = [v[0] for v in PLAYERS.values()]
ent = {}
for i in range(0, len(ids), 40):
    d = get_json("https://www.wikidata.org/w/api.php?" + urllib.parse.urlencode({
        "action":"wbgetentities","ids":"|".join(ids[i:i+40]),"props":"sitelinks|claims|labels","format":"json"}))
    ent.update(d["entities"])
    time.sleep(2)

def claim_vals(e, p):
    return e.get("claims", {}).get(p, [])
pvcache_path = out.replace(".json", ".pv.json")
pvcache = json.load(open(pvcache_path)) if os.path.exists(pvcache_path) else {}

def pv(project, title):
    key = project + "|" + title
    if key in pvcache: return pvcache[key]
    url = ("https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/%s/all-access/user/%s/monthly/20150701/20261130"
           % (project, urllib.parse.quote(title.replace(" ", "_"), safe="")))
    time.sleep(0.8)
    d = get_json(url)
    res = {} if d is None else {it["timestamp"][:6]: it["views"] for it in d["items"]}
    pvcache[key] = res
    return res

def months():
    m = []
    y, mo = 2015, 7
    while (y, mo) <= (2026, 11):
        m.append("%04d%02d" % (y, mo)); mo += 1
        if mo == 13: y += 1; mo = 1
    return m
MONTHS = months()

def stats(series):
    arr = [series.get(m, 0) for m in MONTHS]
    tot = sum(arr)
    last12 = sum(arr[-12:])
    peak12 = max(sum(arr[i:i+12]) for i in range(len(arr)-11))
    return tot, last12, peak12

rows = []
tasks = []
for name, (qid, grp) in PLAYERS.items():
    e = ent[qid]
    sl = e.get("sitelinks", {})
    wp = {k: v["title"] for k, v in sl.items() if is_wp(k)}
    r = {"name": name, "qid": qid, "group": grp,
         "sitelinks_all": len(sl), "sitelinks_wp": len(wp),
         "tm": (claim_vals(e,"P2446") or [{}])[0].get("mainsnak",{}).get("datavalue",{}).get("value"),
         "fbref": (claim_vals(e,"P5750") or [{}])[0].get("mainsnak",{}).get("datavalue",{}).get("value"),
         "awards": len(claim_vals(e,"P166")),
         "wp_titles": wp}
    # Wikidata career stats: sum P1350 (matches played) across P54 statements; goals P1351
    apps = goals = 0; nst = 0
    for st in claim_vals(e, "P54"):
        q = st.get("qualifiers", {})
        for x in q.get("P1350", []):
            try: apps += int(x["datavalue"]["value"]["amount"])
            except Exception: pass
        for x in q.get("P1351", []):
            try: goals += int(x["datavalue"]["value"]["amount"])
            except Exception: pass
        nst += 1
    r.update({"wd_apps_sum": apps, "wd_goals_sum": goals, "wd_p54": nst})
    rows.append(r)

# pageviews: en, es, vi + all projects
def work(args):
    r, proj_key, title = args
    proj = proj_key[:-4] + ".wikipedia"
    return r["qid"], proj_key, pv(proj, title)
TOP = {"enwiki","eswiki","viwiki","dewiki","frwiki","ptwiki","itwiki","arwiki"}  # all-lang sum limited to 8 big editions (rate limits)
for r in rows: r["wp_titles"] = {k: t for k, t in r["wp_titles"].items() if k in TOP}
jobs = [(r, k, t) for r in rows for k, t in r["wp_titles"].items()]
print("pageview calls needed:", len([j for j in jobs if (j[1][:-4]+".wikipedia|"+j[2]) not in pvcache]), flush=True)
t0 = time.time()
results = {}
with ThreadPoolExecutor(1) as ex:
    for n, (qid, k, s) in enumerate(ex.map(work, jobs)):
        results[(qid, k)] = s
        if n % 50 == 0:
            print(n, "/", len(jobs), round(time.time()-t0), "s", flush=True)
            json.dump(pvcache, open(pvcache_path, "w"))
json.dump(pvcache, open(pvcache_path, "w"))
print("pageview time", round(time.time()-t0), "s for", len(jobs), "calls")

for r in rows:
    allm = {}
    for k in r["wp_titles"]:
        s = results[(r["qid"], k)]
        for m, v in s.items(): allm[m] = allm.get(m, 0) + v
        if k in ("enwiki","eswiki","viwiki"):
            r["pv_"+k[:2]] = stats(s)
    r["pv_all"] = stats(allm)
    for k in ("pv_en","pv_es","pv_vi"):
        r.setdefault(k, (0,0,0))
    del r["wp_titles"]
json.dump(rows, open(out, "w"), ensure_ascii=False, indent=1)
