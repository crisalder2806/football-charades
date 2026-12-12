"""Pipeline configuration. Everything tunable lives here."""
import os
from datetime import date

ROOT = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(ROOT, ".cache")
OUT_DIR = os.path.join(ROOT, "out")
OUT_FILE = os.path.join(OUT_DIR, "players.json")
NAMES_CSV = os.path.join(ROOT, "overrides", "names.csv")
TM_DIR = os.path.join(CACHE, "raw-tm")  # its own directory, only ever read with `python3 -I`

TODAY = date.today()
SCHEMA_VERSION = 1

# Generic client identity. No personal info on purpose.
UA = "football-charades-pipeline/1.0 (offline data script)"

# Leagues. To add one (e.g. Serie A): add a row, then check the season-club warnings printed by stage `wikidata`.
#   code : short code used as the key in the output ("t": {"PL": [...]})
#   wd   : Wikidata QID of the league (value of P3450 on the season items, P118 on clubs)
#   tm   : competition_id in the dcaribou transfermarkt-datasets
#   label: regex a season item label must match (some Segunda items are wrongly tagged with the La Liga QID)
LEAGUES = {
    "PL": {"name": "Premier League", "wd": "Q9448",   "tm": "GB1", "label": r"Premier League"},
    "LL": {"name": "La Liga",        "wd": "Q324867", "tm": "ES1", "label": r"La Liga"},
}

FIRST_SEASON = 2000   # season START year (2000 = 2000/01)
LAST_SEASON = 2026    # 2026 = 2026/27 (in progress)

# Wikidata season items whose label is wrong -> real start year.
SEASON_ITEM_FIXES = {"Q61686471": 2019}   # "2018-20 La Liga" is really 2019-20

# Clubs of seasons whose Wikidata item has no participant list (P1923). Replaces whatever Wikidata says.
# Re-check each summer; delete an entry once Wikidata has a proper list.
MANUAL_CLUBS = {
    ("PL", 2025): [  # 2025/26
        "Q9617", "Q18711", "Q19568", "Q19571", "Q19453", "Q19458", "Q9616", "Q19467", "Q5794", "Q18708",
        "Q1128631", "Q1130849", "Q50602", "Q18656", "Q18716", "Q19490", "Q18739", "Q18741", "Q18747", "Q19500",
    ],  # Arsenal, Aston Villa, Bournemouth, Brentford, Brighton, Burnley, Chelsea, Crystal Palace, Everton, Fulham,
        # Leeds, Liverpool, Man City, Man United, Newcastle, Nottm Forest, Sunderland, Spurs, West Ham, Wolves
    ("PL", 2026): [  # 2026/27
        "Q9617", "Q18711", "Q19568", "Q19571", "Q19453", "Q9616", "Q19580", "Q19467", "Q5794", "Q18708",
        "Q19477", "Q9653", "Q1128631", "Q1130849", "Q50602", "Q18656", "Q18716", "Q19490", "Q18739", "Q18741",
    ],  # as above minus Burnley/West Ham/Wolves, plus Coventry, Hull, Ipswich
}

# Clubs missing from an otherwise fine Wikidata participant list (added to it).
EXTRA_CLUBS = {
    ("LL", 2009): ["Q12297"],   # Villarreal CF missing from "2009-10 La Liga" participants
}

# --- Popularity score: 3*log10(sitelinks_wp) + log10(max(pageviews_en_12m, 1)) ---
MIN_SITELINKS = 10          # players with fewer Wikipedia sitelinks are dropped from the output
PV_MIN_SITELINKS = 35       # pageviews are only fetched at/above this; below it pv = 1
SL_WEIGHT = 3.0

USE_WIKI_SQUADS = True      # merge enwiki "Current squad" lists for LAST_SEASON (clubs with links to articles only)
WD_REFRESH_DAYS = 7         # club files for clubs of the LAST_SEASON older than this are refetched

TM_BASE = "https://pub-e682421888d945d684bcae8890b0ec20.r2.dev/data"
TM_FILES = ["games.csv.gz", "appearances.csv.gz"]
