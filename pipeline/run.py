"""CLI: python3 -I pipeline/run.py <stage> [options]. See README.md."""
import os, sys, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

STAGES = ["wikidata", "transfermarkt", "entities", "pageviews", "build"]

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("stage", choices=STAGES + ["all"], help="'all' = every stage except pageviews")
    ap.add_argument("--force", action="store_true", help="wikidata/transfermarkt/entities: ignore the cache")
    ap.add_argument("--limit", type=int, help="pageviews: fetch at most N players this run")
    ap.add_argument("--refresh", action="store_true", help="pageviews: refetch entries cached for an older 12-month window")
    a = ap.parse_args()
    stages = [s for s in STAGES if s != "pageviews"] if a.stage == "all" else [a.stage]
    for s in stages:
        mod = __import__("stage_" + s)
        mod.run(force=a.force, limit=a.limit, refresh=a.refresh)

if __name__ == "__main__":
    main()
