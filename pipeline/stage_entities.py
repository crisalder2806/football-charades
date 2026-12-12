"""Stage 3: Wikidata entity facts for every candidate: English label, enwiki title, number of Wikipedia sitelinks.
wbgetentities, 50 ids per call. Cache: .cache/entities.json {qid: {label, enwiki, sl_wp}}; only missing ids are fetched."""
import time
import config
from lib import http_json, read_json, write_json, cache_path, log
import candidates

NOT_WP = {"commonswiki", "specieswiki", "wikidatawiki", "metawiki", "mediawikiwiki", "sourceswiki", "incubatorwiki",
          "outreachwiki", "foundationwiki", "wikimaniawiki", "testwiki", "test2wiki", "strategywiki", "nostalgiawiki",
          "wikifunctionswiki", "betawikiversity", "donatewiki", "loginwiki", "usabilitywiki", "votewiki", "labswiki",
          "tenwiki", "vecwikt"}

def is_wikipedia(site): return site.endswith("wiki") and site not in NOT_WP

def path(): return cache_path("entities.json")

def run(force=False, **_):
    cand = candidates.load()
    ent = {} if force else read_json(path(), {})
    todo = sorted(q for q in cand if q not in ent)
    log(f"[entities] {len(cand)} candidates, {len(todo)} to fetch")
    for i in range(0, len(todo), 50):
        ids = todo[i:i + 50]
        d = http_json("https://www.wikidata.org/w/api.php?" + "&".join(
            [f"action=wbgetentities", "format=json", "props=sitelinks%7Clabels", "languages=en", "ids=" + "%7C".join(ids)]))
        for q in ids:
            e = d.get("entities", {}).get(q)
            if not e or "missing" in e:
                ent[q] = {"label": None, "enwiki": None, "sl_wp": 0}; continue
            sl = e.get("sitelinks", {})
            ent[q] = {"label": e.get("labels", {}).get("en", {}).get("value"),
                      "enwiki": sl.get("enwiki", {}).get("title"),
                      "sl_wp": sum(1 for s in sl if is_wikipedia(s))}
        write_json(path(), ent)
        log(f"  {min(i + 50, len(todo))}/{len(todo)}")
        time.sleep(1.5)
