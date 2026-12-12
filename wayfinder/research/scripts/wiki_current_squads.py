"""Current-season (2026/27) squads from the 'Current squad' templates of enwiki club articles (CC BY-SA), resolved to Wikidata QIDs.
usage: python3 -I wiki_current_squads.py <out.json> <team QID> ..."""
import sys, re, json, time, urllib.parse, urllib.request
sys.path.insert(0, "/Users/vule/Code/charades/wayfinder/research/scripts")
from wdlib import sparql, UA
def api(params):
    url = "https://en.wikipedia.org/w/api.php?" + urllib.parse.urlencode({**params, "format": "json", "formatversion": 2})
    for i in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as r: return json.loads(r.read().decode(), strict=False)
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            time.sleep(20 * (i + 1))
    raise RuntimeError("wikipedia api throttled")
out, teams = sys.argv[1], sys.argv[2:]
vals = " ".join("wd:" + t for t in teams)
titles = {r["t"].rsplit("/", 1)[-1]: r["title"] for r in sparql(f"""SELECT ?t ?title WHERE {{ VALUES ?t {{ {vals} }} ?a schema:about ?t ; schema:isPartOf <https://en.wikipedia.org/> ; schema:name ?title }}""")}
res = {}
for q, title in titles.items():
    wt = api({"action": "parse", "page": title, "prop": "wikitext", "redirects": 1})["parse"]["wikitext"]
    names = []
    for m in re.finditer(r"\{\{\s*(?:Football squad(?: player| start)?|Fs player)[^{}]*?\|\s*name\s*=\s*(\[\[[^\]]+\]\]|[^|}]+)", wt, flags=re.I):
        raw = m.group(1).strip(); l = re.match(r"\[\[([^\]|]+)(?:\|([^\]]+))?\]\]", raw)
        names.append((l.group(1), l.group(2) or l.group(1)) if l else (None, raw))
    res[q] = {"club": title, "players": names}; print(title, len(names), flush=True); time.sleep(4)
# resolve link targets -> QIDs
links = sorted({a for v in res.values() for a, _ in v["players"] if a})
qid = {}
for i in range(0, len(links), 50):
    d = api({"action": "query", "prop": "pageprops", "ppprop": "wikibase_item", "titles": "|".join(links[i:i+50]), "redirects": 1})["query"]
    norm = {n["from"]: n["to"] for n in d.get("normalized", [])}; red = {n["from"]: n["to"] for n in d.get("redirects", [])}
    pq = {p["title"]: p.get("pageprops", {}).get("wikibase_item") for p in d["pages"]}
    for t in links[i:i+50]:
        x = norm.get(t, t); x = red.get(x, x); qid[t] = pq.get(x)
    time.sleep(1)
for v in res.values(): v["players"] = [{"qid": qid.get(a) if a else None, "name": n} for a, n in v["players"]]
json.dump(res, open(out, "w"), ensure_ascii=False, indent=1)
print("clubs", len(res), "players", sum(len(v["players"]) for v in res.values()), "unresolved", sum(1 for v in res.values() for p in v["players"] if not p["qid"]))
