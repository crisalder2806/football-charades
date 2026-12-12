# Player data pipeline

Offline, Python 3 stdlib only. Produces `out/players.json`, the static file the game reads.

```
{"v":1,"generated":"2026-12-12","leagues":{"PL":"Premier League","LL":"La Liga"},
 "players":[{"id":"Q39444","n":"Ronaldinho","s":12.4,"t":{"LL":[2003,2004]}}, ...]}
```

- `id` Wikidata QID. `n` display name. `s` popularity score. `t` league code -> sorted season **start** years (2003 = 2003/04).
- Players are sorted by `s` descending; players with fewer than `MIN_SITELINKS` (10) Wikipedia sitelinks are dropped.
- Score: `3*log10(sitelinks_wp) + log10(max(pageviews_en_12m, 1))`. Pageviews are only fetched for `sitelinks_wp >= 35`; everyone else uses 1.
- Name: enwiki title without the trailing `(...)`, overridden by `overrides/names.csv`. Players whose display names collide get their birth year: `Luis Suárez (1987)`.

Sources: Wikidata (SPARQL + API, CC0), `dcaribou/transfermarkt-datasets` (CC0, scraped from Transfermarkt; personal, non-commercial use), enwiki "Current squad" lists (CC BY-SA, 2026/27 only), Wikimedia pageviews API. Research behind the choices: `../wayfinder/research/`.

## Stages

Run from anywhere with `python3 -I`. Every stage caches under `.cache/` (gitignored) and resumes where it stopped.

```
python3 -I pipeline/run.py wikidata        # 1  ~20 min first time (club files ~12 min, Wikipedia squads ~6 min)
python3 -I pipeline/run.py transfermarkt   # 2  downloads 50 MB, ~1-2 min
python3 -I pipeline/run.py entities        # 3  ~12 min first time (10.8k candidates, 50 per call)
python3 -I pipeline/run.py pageviews       # 4  ~2.5 h for the ~1,750 players with >= 35 sitelinks, resumable
python3 -I pipeline/run.py build           # 5  seconds, offline
python3 -I pipeline/run.py all             # 1,2,3,5 (never pageviews)
```

| Stage | What it does | Cache |
|---|---|---|
| `wikidata` | Season items -> participating clubs (`P1923`); per club, every dated `P54` stint of players with >= 10 sitelinks (one SPARQL query per club, ~90 clubs); current-season squads from Wikipedia | `.cache/wikidata/` |
| `transfermarkt` | Downloads `games` + `appearances` into `.cache/raw-tm/` (its own directory, read only with `python3 -I`), sums league minutes per player/league/season, maps TM ids to QIDs (`P2446`) for players Wikidata has no club stint for | `.cache/transfermarkt/`, `.cache/raw-tm/` |
| `entities` | English label, enwiki title, number of Wikipedia sitelinks for every candidate (`wbgetentities`, 50 per call) | `.cache/entities.json` |
| `pageviews` | enwiki views over the last 12 full months, descending sitelinks order, 1 req/s base delay, `Retry-After` backoff | `.cache/pageviews.json` |
| `build` | Applies the season rule, merges the sources, scores, names, writes `out/players.json` | none |

Season membership (a player belongs to league L in season y when any of these holds):
1. a dated Wikidata `P54` stint at a club of L in y (rule `summer_sy`, see `stage_wikidata.in_season`: year-only dates are summer moves; undated stints are ignored),
2. 2012/13-2025/26: more than 0 league minutes in Transfermarkt,
3. the current season: listed in the club's Wikipedia "Current squad" template.

## Re-running each season

1. In `config.py` raise `LAST_SEASON` (2027 = 2027/28). Leave `FIRST_SEASON`.
2. Check the club lists: `run.py wikidata` prints `WARN` for any league-season whose club list is not 20 clubs. The newest seasons often have no participant list on Wikidata yet. Declare the 20 clubs in `MANUAL_CLUBS` (replaces the list) or add missing ones in `EXTRA_CLUBS`, QIDs as comments-by-name. Delete a manual entry once Wikidata has a proper list. Verify promotion/relegation by hand: 2025/26 and 2026/27 Premier League are currently manual.
3. `run.py all` (cached clubs older than `WD_REFRESH_DAYS` and current-season clubs are refetched; add `--force` to refetch everything).
4. Transfermarkt: the dataset's upstream paused in July 2026, so 2026/27 has no minutes. If it resumes, delete `.cache/raw-tm/` and `.cache/transfermarkt/` and run `transfermarkt` again. Upstream files change, so keep a copy if you need a reproducible build.
5. `run.py pageviews` (only new players are fetched; add `--refresh` to refetch entries whose 12-month window is older than the current one, which is a full re-run, do that about once a year).
6. `run.py build`, review, copy `out/players.json` to the web app's `data/`.

### The pageviews run

Wikimedia throttles anonymous clients (about 0.2 calls/s sustained, answers 429 with `Retry-After`). The stage sleeps through that. It is safe to interrupt (Ctrl-C, kill) and restart: progress is saved every 10 players. To test: `run.py pageviews --limit 50`. For the real run start it in the background, for example:

```
cd pipeline && nohup python3 -I run.py pageviews > .cache/pageviews.log 2>&1 &
```

Build can be run at any time meanwhile; players without cached views score with pv = 1 and `build` reports how many are still missing.

## Overrides

`overrides/names.csv`: `qid,name,note`. Lines starting with `#` are ignored. Use it for titles that are the full name (`Raúl González` -> `Raúl`). After a build, scan the top of `out/players.json` for names that look off and add rows.

## Adding a league

Add a row to `LEAGUES` in `config.py` (`wd` = league QID on Wikidata, `tm` = Transfermarkt competition id, `label` = regex for the season item labels), run `wikidata` and read the `WARN` lines: some leagues lack participant lists for some seasons (Serie A 2004/05 and 2023/24-2026/27 at last check) and need `MANUAL_CLUBS`. The output format already keys seasons by league code.

## Known gaps

- Wikidata records squad membership, not appearances. Before 2012/13 (no Transfermarkt) and in 2026/27, youth and bench players who never played can appear; the sitelinks floor and the difficulty filter remove most of them. For 2012-2025 the rule is "minutes > 0 OR Wikidata membership", so zero-minute squad members that Wikidata lists are still included.
- Recent seasons are thinner on Wikidata (missing dates); Transfermarkt and the Wikipedia squads fill most of it. Players with no article link in a squad list, and TM players with no Wikidata item, are lost.
- Players without an enwiki article use their English Wikidata label and score with pv = 1.
- Page moves on enwiki can undercount recent pageviews of a handful of players (the API counts per title).
