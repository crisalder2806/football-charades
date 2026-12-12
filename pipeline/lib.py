"""Shared helpers: HTTP with backoff, SPARQL, atomic JSON cache."""
import json, os, sys, time, urllib.parse, urllib.request, urllib.error
import config

def log(*a):
    print(*a, file=sys.stderr, flush=True)

def read_json(path, default=None):
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def write_json(path, obj, indent=None):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, separators=(",", ":") if indent is None else None, indent=indent)
    os.replace(tmp, path)

def cache_path(*parts):
    return os.path.join(config.CACHE, *parts)

def http_json(url, data=None, accept="application/json", timeout=120, tries=8, none_on_404=False):
    """GET (or POST form data) returning parsed JSON. Honours Retry-After on 429/503."""
    body = urllib.parse.urlencode(data).encode() if data is not None else None
    for i in range(tries):
        req = urllib.request.Request(url, data=body, headers={"User-Agent": config.UA, "Accept": accept})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode("utf-8"), strict=False)
        except urllib.error.HTTPError as e:
            if e.code == 404 and none_on_404:
                return None
            if e.code in (429, 500, 502, 503, 504):
                wait = int(e.headers.get("Retry-After") or 0) or 15 * (i + 1)
                log(f"  HTTP {e.code}, waiting {wait + 1}s ({url[:80]})")
                time.sleep(wait + 1)
                continue
            raise
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, ConnectionError) as e:
            log(f"  retry {i} {type(e).__name__}: {str(e)[:80]}")
            time.sleep(10 * (i + 1))
    raise RuntimeError("giving up: " + url[:120])

def sparql(query, tries=6):
    """Run a SPARQL query on WDQS (POST). Returns bindings as flat {var: value} dicts."""
    res = http_json("https://query.wikidata.org/sparql", data={"query": query},
                    accept="application/sparql-results+json", timeout=100, tries=tries)
    return [{k: v["value"] for k, v in b.items()} for b in res["results"]["bindings"]]

def qid_of(uri):
    return uri.rsplit("/", 1)[-1]
