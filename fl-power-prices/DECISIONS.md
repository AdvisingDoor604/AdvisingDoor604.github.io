# Decisions

| Decision | Alternative | Why |
|---|---|---|
| EIA Form 861 | EIA API, utility tariff PDFs | No key needed, it covers every Florida utility the same way, and 12 years are available. Tariff PDFs differ by utility and aren't comparable |
| Average revenue ÷ kWh as "price" | Published base rates | It captures what households actually paid, including fuel. Base rates leave out fuel, which drove most of the 2022–2023 increase |
| DuckDB + dbt | Pandas only, Postgres | SQL models with tests are what analytics teams use. DuckDB needs no server |
| Find columns by header text | Fixed positions | Positions changed in 2017, 2019 and 2024. Fixed offsets silently produced wrong numbers, and the tests caught it |
| Drop Behind-the-Meter and Adjustment rows | Keep everything | They aren't utilities sending bills, and they created duplicate keys |
| IEEE reliability, with and without major events | One combined number | Without major events shows everyday reliability. With them shows hurricane years (TECO 2024: 4,240 minutes) |
| 1,000 kWh bill comparison | Each utility's real average bill | Usage varies by utility. A fixed 1,000 kWh compares price alone |
| Static HTML dashboard | Streamlit Cloud | No account needed, and it can be hosted free on GitHub Pages |
