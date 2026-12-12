"""Pick a small, varied sample (famous + ambiguous names + random early-2000s/current-season) from snapshot_full.json."""
import json, random, sys
snap = json.load(open(sys.argv[1])); out = sys.argv[2]
byname = {}
for p in snap.values(): byname.setdefault((p["name"] or "").lower(), []).append(p)
want = ["Ronaldinho", "Zinedine Zidane", "Raúl", "Luís Figo", "Thierry Henry", "David Beckham", "Wayne Rooney", "Cristiano Ronaldo", "Xavi", "Carles Puyol",
        "Lionel Messi", "Andrés Iniesta", "Pedri", "Lamine Yamal", "Vinícius Júnior", "Erling Haaland", "Bukayo Saka", "Steven Gerrard", "Frank Lampard",
        "Fernando Torres", "Kepa Arrizabalaga", "Kaká", "Ronaldo", "Alex", "Rodri", "Luis Suárez", "Raúl Bravo", "Juan Carlos Valerón", "Ruud van Nistelrooy", "Michael Carrick"]
sample = []
for n in want:
    c = sorted(byname.get(n.lower(), []), key=lambda p: -p["sl"])
    sample += c[:3] if n in ("Rodri", "Luis Suárez") else c[:1]
rnd = random.Random(7)
early = [p for p in snap.values() if any(s["y"] == 2000 for s in p["seasons"]) and p["sl"] >= 10 and p not in sample]
cur = [p for p in snap.values() if any(s["y"] == 2026 for s in p["seasons"]) and p["sl"] >= 10 and p not in sample]
sample += rnd.sample(early, 8) + rnd.sample(cur, 8)
def compact(p):
    return {"id": p["id"], "name": p["name"], "dob": p["dob"], "tm": p["tm"], "sitelinks": p["sl"],
            "seasons": [{"lg": s["lg"], "season": f'{s["y"]}/{str(s["y"]+1)[2:]}', "club": " / ".join(s["clubs"]), "min": s["min"]} for s in sorted(p["seasons"], key=lambda s: (s["lg"], s["y"]))]}
json.dump([compact(p) for p in sample], open(out, "w"), ensure_ascii=False, indent=1)
print(len(sample), "players;", sum(len(p["seasons"]) for p in sample), "season rows")
for p in sample:
    ys = sorted(s["y"] for s in p["seasons"]); lgs = "+".join(sorted({s["lg"] for s in p["seasons"]}))
    print(f'{p["id"]:>11} {p["name"]:<28} {p["dob"]} sl={p["sl"]:<3} {lgs:<5} {ys[0]}-{ys[-1]} n={len(ys)}')
