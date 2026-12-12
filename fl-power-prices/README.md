# Florida residential power prices, 2013–2024

**Question:** what have Florida households actually paid for electricity over the last 12 years, by utility and by type of utility, and does paying more buy better reliability?

**Answer (from the data):**
- Investor-owned utilities went from the **cheapest** kind of Florida utility in 2013 (11.05¢/kWh, against 11.72¢ for municipal and 12.27¢ for co-op) to the **most expensive** in 2024 (14.44¢, against 13.07¢ and 13.34¢).
- At 1,000 kWh a month, a Gainesville Regional Utilities customer paid about **$24/month more** than a JEA customer in 2024. JEA was the cheapest of the six largest utilities.
- Duke Energy Florida rose 33%, FPL 32%, Orlando Utilities 48% and JEA 2% between 2013 and 2024.
- Paying more didn't buy reliability. Across the 18 utilities reporting IEEE outage data in 2024, higher-priced utilities had *more* everyday outage minutes (correlation 0.60). With that few utilities this is a pattern, not proof.

Dashboard: `docs/index.html`

## Data
- **Source:** U.S. EIA Form 861, the annual survey every U.S. utility files. The years 2013–2024 are kept as downloaded in `raw/`.
- **Rows used:** the Florida rows only, about 60 utilities a year, from the residential sales file (revenue, kWh, customers) and the reliability file (SAIDI and SAIFI).

## How it's built
```
raw/*.zip  --extract.py-->  DuckDB raw tables  --dbt-->  staging views  -->  marts  --build_dashboard.py-->  docs/index.html
```
- `extract.py` reads 12 years of EIA spreadsheets and finds the columns by their headers, because the layout changes between years.
- **dbt models:**
  - `stg_sales`: price per kWh, usage and average bill per utility-year.
  - `stg_reliability`: outage minutes and counts.
  - `fct_utility_year`: the two joined, plus the gap to the state average.
  - `mart_peer_bills`: the six largest utilities at a 1,000 kWh bill.
  - `mart_ownership_trend`: price by ownership type.
- **15 dbt tests:** no nulls in keys, one row per utility per year, prices within a 3–60¢ range, FPL present in all 12 years, and allowed ownership values.

## Run it
```
pip install duckdb dbt-duckdb pandas openpyxl xlrd plotly
python extract.py
cd dbt && dbt build --profiles-dir . && cd ..
python build_dashboard.py
```

## Problems the tests caught
1. **Duplicate utility-years.** EIA lists rooftop-solar sellers (Tesla/SolarCity, Sunrun) and statistical "Adjustment" rows under the same IDs, once per balancing area. They aren't utilities that bill households, so they're excluded.
2. **FPL missing for 2019.** The 2019 file has an extra "Short Form" column that shifted every number one place, so revenue read as blank. Extraction now finds the RESIDENTIAL block by its header and checks its sub-headers.
3. **Reliability layout change.** The 2024 file switched to grouped headers. Extraction locates the IEEE block by name and checks the labels before reading it.

## Limits
- "Price" is average revenue per kWh, so it includes fuel and fixed charges. It isn't a published tariff.
- Reliability covers only utilities that report the IEEE standard.
- Correlation isn't cause. Storm exposure and territory density also drive outages.

See `DECISIONS.md` for the choices behind each step. AI coding agents wrote much of the code under my direction. I chose the question, checked the numbers against the raw files, and wrote the findings.
