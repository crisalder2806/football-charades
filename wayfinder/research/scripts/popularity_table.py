#!/usr/bin/env python3
"""Print the markdown test table: per-player values and rank under each metric. usage: popularity_table.py test30.json"""
import json, sys, math
rows = json.load(open(sys.argv[1]))
TIER = {}
src = open(__file__.rsplit("/",1)[0] + "/popularity_rank.py").read()
start = src.index("TIER = {"); end = src.index("\nL = lambda")
exec(src[start:end])
for r in rows:
    r["tier"] = TIER[r["name"]]
    r["score"] = 3*math.log10(r["sitelinks_wp"]) + math.log10(max(r["pv_en"][1], 1))
def ranks(key):
    o = sorted(rows, key=lambda r: -key(r)); return {r["name"]: i+1 for i, r in enumerate(o)}
R = {"sl": ranks(lambda r: r["sitelinks_wp"]), "en12": ranks(lambda r: r["pv_en"][1]), "all12": ranks(lambda r: r["pv_all"][1]),
     "entot": ranks(lambda r: r["pv_en"][0]), "score": ranks(lambda r: r["score"])}
print("| Hạng điểm | Cầu thủ | Tier tay | sitelinks (hạng) | en 12th (hạng) | 8 ngôn ngữ 12th (hạng) | en từ 2015 (hạng) | Điểm 3·log(sl)+log(en12) |")
print("|---|---|---|---|---|---|---|---|")
for r in sorted(rows, key=lambda r: R["score"][r["name"]]):
    n = r["name"]
    f = lambda v: f"{v/1e6:.2f}M" if v >= 1e6 else f"{v/1e3:.0f}k"
    print(f"| {R['score'][n]} | {n} | {r['tier']} | {r['sitelinks_wp']} ({R['sl'][n]}) | {f(r['pv_en'][1])} ({R['en12'][n]}) | {f(r['pv_all'][1])} ({R['all12'][n]}) | {f(r['pv_en'][0])} ({R['entot'][n]}) | {r['score']:.2f} |")
