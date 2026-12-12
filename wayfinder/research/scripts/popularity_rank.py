#!/usr/bin/env python3
"""Rank the test set per metric + combos; Spearman vs hand-assigned fame tier.
usage: popularity_rank.py test30.json"""
import json, sys, math
rows = json.load(open(sys.argv[1]))
TIER = {  # author's judgement of fame for a Vietnamese football viewer: 5 = everyone, 1 = nobody
 "Lionel Messi":5,"Cristiano Ronaldo":5,"Ronaldinho":5,"Ronaldo (R9)":5,"David Beckham":5,"Zinedine Zidane":5,
 "Wayne Rooney":5,"Erling Haaland":5,"Mohamed Salah":5,"Thierry Henry":5,
 "Frank Lampard":4,"Xavi":4,"Steven Gerrard":4,"Andrés Iniesta":4,"Iker Casillas":4,"Kevin De Bruyne":4,"Son Heung-min":4,
 "Vinícius Júnior":4,"Fernando Torres":4,"Raúl":4,"Cesc Fàbregas":4,"Michael Owen":4,"Pedri":4,
 "Dimitar Berbatov":3,"Santi Cazorla":3,"Robbie Fowler":3,"Kieran Trippier":3,"Gaizka Mendieta":3,"Joaquín":3,"Jerzy Dudek":3,
 "Ben Thatcher":1,"Dean Kiely":1,"Michael Ricketts":1,"Ricardo Fuller":1,"Jlloyd Samuel":1,"Aitor Ocio":1,
 "Vitaly Janelt":1,"Jack Stephens":1,"Max Aarons":1,"Jon Moncayola":1}
L = lambda x: math.log10(1 + x)
for r in rows:
    r["tier"] = TIER[r["name"]]
    r["m_sitelinks_wp"] = r["sitelinks_wp"]
    r["m_pv_en_total"] = r["pv_en"][0]; r["m_pv_en_12m"] = r["pv_en"][1]; r["m_pv_en_peak12"] = r["pv_en"][2]
    r["m_pv_vi_total"] = r["pv_vi"][0]
    r["m_pv_all_total"] = r["pv_all"][0]; r["m_pv_all_12m"] = r["pv_all"][1]; r["m_pv_all_peak12"] = r["pv_all"][2]
    r["m_awards"] = r["awards"]; r["m_wd_apps"] = r["wd_apps_sum"]
def rank(vals):  # average ranks, ascending
    idx = sorted(range(len(vals)), key=lambda i: vals[i]); rk = [0]*len(vals); i = 0
    while i < len(idx):
        j = i
        while j+1 < len(idx) and vals[idx[j+1]] == vals[idx[i]]: j += 1
        for k in range(i, j+1): rk[idx[k]] = (i+j)/2+1
        i = j+1
    return rk
def spearman(a, b):
    ra, rb = rank(a), rank(b); n = len(a); ma = sum(ra)/n; mb = sum(rb)/n
    c = sum((x-ma)*(y-mb) for x, y in zip(ra, rb))
    return c / math.sqrt(sum((x-ma)**2 for x in ra) * sum((y-mb)**2 for y in rb))
def z(vals):
    m = sum(vals)/len(vals); s = (sum((v-m)**2 for v in vals)/len(vals))**.5 or 1
    return [(v-m)/s for v in vals]
# combos (z-scores of logs)
zs = z([L(r["m_sitelinks_wp"]) for r in rows]); zp = z([L(r["m_pv_all_peak12"]) for r in rows]); zt = z([L(r["m_pv_all_total"]) for r in rows])
zp12 = z([L(r["m_pv_all_12m"]) for r in rows])
for i, r in enumerate(rows):
    r["m_COMBO_sl+peak12"] = zs[i] + zp[i]
    r["m_COMBO_sl+total"] = zs[i] + zt[i]
    r["m_COMBO_sl+12m"] = zs[i] + zp12[i]
ze = z([L(r["m_pv_en_12m"]) for r in rows])
for i, r in enumerate(rows):
    r["m_COMBO_sl+en12m"] = zs[i] + ze[i]
def inversions(m):
    inv = tot = 0
    for a in rows:
        for b in rows:
            if a["tier"] > b["tier"]:
                tot += 1; inv += (a[m] < b[m])
    return inv, tot
metrics = [k for k in rows[0] if k.startswith("m_")]
print("Spearman vs hand tier (n=%d):" % len(rows))
for m in sorted(metrics, key=lambda m: -spearman([r[m] for r in rows], [r["tier"] for r in rows])):
    print("  %-22s %.3f" % (m[2:], spearman([r[m] for r in rows], [r["tier"] for r in rows])))
print("\nTier inversions (higher-tier player scored below lower-tier):")
for m in sorted(metrics, key=lambda m: inversions(m)[0]):
    print("  %-22s %d / %d" % (m[2:], *inversions(m)))
print()
show = sys.argv[2:] or ["m_sitelinks_wp","m_pv_all_peak12","m_pv_en_12m","m_COMBO_sl+peak12"]
for m in show:
    print("== ranked by", m[2:])
    for i, r in enumerate(sorted(rows, key=lambda r: -r[m]), 1):
        v = r[m]; v = round(v, 2) if isinstance(v, float) else v
        print("  %2d  %-20s tier%d  %s" % (i, r["name"], r["tier"], v))
print("\n== raw")
print("name | tier | sl_all | sl_wp | en_total | en_12m | vi_total | all15_total | all15_12m | all15_peak12 | awards | wd_apps | tm | fbref")
for r in sorted(rows, key=lambda r: (-r["tier"], -r["sitelinks_wp"])):
    print(" | ".join(str(x) for x in [r["name"], r["tier"], r["sitelinks_all"], r["sitelinks_wp"], r["pv_en"][0], r["pv_en"][1], r["pv_vi"][0], r["pv_all"][0], r["pv_all"][1], r["pv_all"][2], r["awards"], r["wd_apps_sum"], r["tm"], r["fbref"]]))
