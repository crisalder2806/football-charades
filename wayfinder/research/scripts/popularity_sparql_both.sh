#!/bin/sh
# One WDQS POST (limit seen: 1 req/min). usage: popularity_sparql_both.sh query.rq out.json
curl -s -m 150 -w "HTTP %{http_code} %{time_total}s\n" -A "football-charades-research/0.1 (offline research script)" \
  -H "Accept: application/sparql-results+json" --data-urlencode "query@$1" -o "$2" https://query.wikidata.org/sparql
