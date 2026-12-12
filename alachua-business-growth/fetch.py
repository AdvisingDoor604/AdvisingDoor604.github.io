"""Download Census County Business Patterns for every Florida county, 2-digit NAICS sectors, for two years.
Saves raw JSON responses in raw/ untouched."""
import json, urllib.request
from pathlib import Path

RAW = Path(__file__).parent / "raw"
RAW.mkdir(exist_ok=True)
for year in (2019, 2023):
    url = (f"https://api.census.gov/data/{year}/cbp?get=NAME,NAICS2017,NAICS2017_LABEL,ESTAB,EMP,PAYANN"
           f"&for=county:*&in=state:12&NAICS2017=*")
    req = urllib.request.Request(url, headers={"User-Agent": "portfolio-analysis"})
    data = json.load(urllib.request.urlopen(req, timeout=120))
    (RAW / f"cbp_{year}_fl_counties.json").write_text(json.dumps(data), encoding="utf-8")
    print(year, len(data) - 1, "rows", data[0])
