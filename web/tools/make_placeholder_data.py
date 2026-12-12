"""Convert the research sample into web/data/players.json (schema v1).

PLACEHOLDER: the sample has Wikipedia sitelinks but no pageviews, so the
popularity score "s" here is 3*log10(sitelinks) + 4.5, not the real metric.
The real file will come from the data pipeline script.

Run: python3 -I tools/make_placeholder_data.py
"""
import json
import math
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SAMPLE = ROOT.parent / "wayfinder" / "research" / "samples" / "sample_players.json"
OUT = ROOT / "data" / "players.json"

LEAGUES = {"PL": "Premier League", "LL": "La Liga"}
LEAGUE_ALIASES = {"PL": "PL", "EPL": "PL", "LL": "LL", "LALIGA": "LL"}


def season_start(season):
    return int(season.split("/")[0])


def convert(sample):
    players = {}
    for p in sample:
        entry = players.setdefault(p["id"], {
            "id": p["id"],
            "n": p["name"],
            "s": round(3 * math.log10(max(p.get("sitelinks") or 1, 1)) + 4.5, 2),
            "t": {},
        })
        for row in p["seasons"]:
            code = LEAGUE_ALIASES.get(row["lg"].upper())
            if code:
                entry["t"].setdefault(code, set()).add(season_start(row["season"]))
    for entry in players.values():
        entry["t"] = {code: sorted(years) for code, years in sorted(entry["t"].items())}
    return [e for e in players.values() if e["t"]]


def main():
    players = convert(json.loads(SAMPLE.read_text(encoding="utf-8")))
    lines = ",\n".join("    " + json.dumps(p, ensure_ascii=False, separators=(",", ":")) for p in players)
    head = json.dumps({"v": 1, "generated": date.today().isoformat(), "leagues": LEAGUES}, ensure_ascii=False)
    OUT.write_text(head[:-1] + ',\n  "players": [\n' + lines + "\n  ]\n}\n", encoding="utf-8")
    print(f"wrote {len(players)} players to {OUT}")


if __name__ == "__main__":
    main()
