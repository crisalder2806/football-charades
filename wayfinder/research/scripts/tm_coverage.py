import csv, gzip, sys, collections
d = sys.argv[1]
games = {}
with gzip.open(f"{d}/games.csv.gz", "rt", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        if r["competition_id"] in ("GB1", "ES1"):
            games[r["game_id"]] = (r["competition_id"], r["season"])
gcount = collections.Counter(games.values())
players = collections.defaultdict(set); apps = collections.Counter()
with gzip.open(f"{d}/appearances.csv.gz", "rt", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        k = games.get(r["game_id"])
        if k:
            players[k].add(r["player_id"]); apps[k] += 1
print("comp season games appearances distinct_players")
for k in sorted(gcount):
    print(k[0], k[1], gcount[k], apps[k], len(players[k]))
allp = {c: set().union(*[v for kk, v in players.items() if kk[0] == c]) for c in ("GB1", "ES1")}
print("distinct GB1", len(allp["GB1"]), "ES1", len(allp["ES1"]), "union", len(allp["GB1"] | allp["ES1"]))
