import json, time, urllib.parse, urllib.request
UA = "football-charades-research/0.1 (offline research script)"
def sparql(q, retries=6):
    data = urllib.parse.urlencode({"query": q}).encode()
    for i in range(retries):
        try:
            req = urllib.request.Request("https://query.wikidata.org/sparql", data=data,
                headers={"Accept": "application/sparql-results+json", "User-Agent": UA})
            with urllib.request.urlopen(req, timeout=120) as r:
                return [{k: v["value"] for k, v in b.items()} for b in json.loads(r.read().decode("utf-8"), strict=False)["results"]["bindings"]]
        except Exception as e:
            print("retry", i, e); time.sleep(15 * (i + 1))
    raise RuntimeError("sparql failed")
