# Gainesville business growth: Excel dashboard + memo

How has Alachua County's private economy grown since 2019 compared with Florida and peer metros? Where does it specialize?

- **`alachua-business-growth.xlsx`**: 2,344 rows of Census data on a Data sheet, plus:
  - **Dashboard:** KPI tiles and three charts.
  - **Alachua vs Florida:** a SUMIFS table by sector with growth, growth gap, location quotient and average pay. Conditional formatting marks specialties and laggards.
  - **Peer counties:** Gainesville, Tallahassee, Jacksonville, Tampa and Orlando.

  Every number is a formula, so you can trace any figure back to raw rows.
- **`MEMO.md`**: a one-page memo with the findings and their limits.
- **`growth_by_sector.png`**: the chart used in the memo.

## Findings
- Private jobs: Alachua **+3.2%**, Florida **+12.7%** (2019 → 2023). Tallahassee +3.6%. Jacksonville, Tampa and Orlando +9 to 11%.
- Health care is the specialty (location quotient 2.19), but it grew 1.6% vs 9.7% statewide.
- Finance and insurance −20% (state +26%). Professional services +2% (state +15%).
- Average private pay is $53,600, 11% below the state.

## How it was checked
- `build_workbook.py` writes the formulas and, separately, computes the same figures in pandas (`expected.json`).
- `verify.py` recalculates the workbook headlessly in LibreOffice and compares 99 values. Result: 0 failures.
- Verification caught one problem: the "Unclassified" code (99) behaved inconsistently between years. It's a filler category, so I dropped it.

## Data
- Census County Business Patterns county files `cbp19co.zip` and `cbp23co.zip`, from www2.census.gov (`raw/`).
- The Census API now requires a key, so I used the public bulk files.
- I merged NAICS 31–33, 44–45 and 48–49 into single sectors.

## Run
`python build_workbook.py && python verify.py && python memo_chart.py`

AI coding agents wrote most of the code under my direction. I chose the question, the metrics and the peer set, checked the output and wrote the memo.
