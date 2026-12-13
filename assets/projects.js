// Paths are relative to the site root. Full https:// links work too.
const projects = [
  {
    title: "Bilingual AI Audit", field: "AI evaluation", image: "assets/audit.png",
    question: "Does the answer change when a Floridian asks in Spanish?",
    text: "I asked Claude, GPT and Gemini 30 practical Florida questions in English and in Spanish, then compared every pair with two independent AI judges and a sourced answer key. Asked how long a new resident has to register a car, Claude said 10 days in English, which is correct, and 30 days in Spanish, which is wrong.",
    note: "145 answers in total. The two AI judges barely agreed (κ = 0.01), so the paired answers and source checks are the real evidence. My first run cut off 15 of 30 Spanish answers. I caught it and re-ran everything.",
    links: {"Compare answers":"bilingual-ai-audit/report.html","Write-up and limits":"https://github.com/AdvisingDoor604/AdvisingDoor604.github.io/blob/main/bilingual-ai-audit/README.md"}
  },
  {
    title: "Florida Power Prices", field: "Data engineering", image: "fl-power-prices/docs/thumbnail.png",
    question: "How did residential electricity prices change across Florida?",
    text: "Twelve years of federal EIA utility filings, 2013 to 2024, loaded with DuckDB and modeled in dbt with 15 passing tests.",
    note: "Investor-owned utility prices rose from 11.1¢ to 14.4¢/kWh. Municipal utilities rose from 11.7¢ to 13.1¢. Gainesville's GRU costs $24/month more than JEA for 1,000 kWh.",
    links: {"Explore dashboard":"fl-power-prices/docs/index.html","Write-up":"https://github.com/AdvisingDoor604/AdvisingDoor604.github.io/blob/main/fl-power-prices/README.md"}
  },
  {
    title: "Alachua County Job Growth", field: "Excel analysis", image: "alachua-business-growth/growth_by_sector.png",
    question: "Where did local job growth fall behind the rest of Florida?",
    text: "An all-formula Excel workbook on Census County Business Patterns, with a one-page memo, cross-checked against pandas (99 of 99 checks).",
    note: "Private jobs in Alachua County grew 3.2% from 2019 to 2023, against 12.7% statewide. Health care, the county's specialty, grew 1.6% vs 9.7%.",
    links: {"Excel workbook":"alachua-business-growth/alachua-business-growth.xlsx","Workbook preview":"alachua-business-growth/workbook_preview.png","Memo":"https://github.com/AdvisingDoor604/AdvisingDoor604.github.io/blob/main/alachua-business-growth/MEMO.md"}
  },
  {
    title: "Meridian Aluminum", field: "Commercial analysis", image: "assets/meridian.svg", evidence: "meridian-aluminum/preview.png",
    question: "Can a broker profit from Iowa's highway sign contracts?",
    text: "I compared planned aluminum panel orders with the volume a broker would need to earn the target fee. August reached 4.7 tonnes and October 3.0. Both fell short of the estimated 16.7-tonne threshold.",
    note: "I recommended passing on routine orders and testing a paid exception when an approved fabricator can't cover a released order. Prices are illustrative. I did not verify live quotes.",
    links: {"Executive memo":"meridian-aluminum/Meridian%20executive%20recommendation.pdf","Full assessment":"meridian-aluminum/Meridian%20aluminum%20assessment.pdf","Evidence workbook":"meridian-aluminum/Meridian%20evidence.xlsx"}
  },
  {
    title: "Second Dispatch", field: "Energy systems", image: "assets/dispatch.svg", evidence: "assets/second-dispatch-preview.png",
    question: "The meter reads the same. Can the grid count on the same power cut?",
    text: "A simulator of a data center answering two back-to-back grid power reduction requests. At the same 495.888 kW meter reading, it screened a 20-minute offer of 110 kW after an earlier dispatch, and 115 kW without one.",
    note: "12 synthetic compute jobs on 344 nodes. The constraint is simple: every job still finishes on time.",
    links: {"Simulation & source":"https://github.com/AdvisingDoor604/second-dispatch"}
  },
  {
    title: "Predictive Markets", field: "Forecasting", image: "assets/predictive-markets-preview.png",
    question: "How do you keep a short-term forecast honest?",
    text: "n8n workflows freeze each question, log timestamped forecasts from GPT, Claude and Gemini, and score them with a Brier score. A paper exercise, no money traded.",
    note: "A trend rule backtested on 63 settled Kalshi contracts lost to an always-NO baseline (Brier 0.221 vs 0.159).",
    links: {"Workflow & code":"https://github.com/AdvisingDoor604/predictive-markets"}
  },
  {
    title: "Inspection Camera Bracket", field: "Mechanical design", fit: true, image: "inspection-camera-bracket/MC-01-CAD-Render-Rev-A.png",
    question: "Will the camera mount keep its dimensions through a CAD export?",
    text: "A one-piece bench mount in FreeCAD, with a technical drawing, an inspection sheet and 55 CAD dimension checks, including the re-imported STEP file.",
    note: "The fit is simulated. The physical part has not been printed and measured yet.",
    links: {"Technical drawing":"inspection-camera-bracket/MC-01-Technical-Drawing-Rev-A.pdf","STEP":"inspection-camera-bracket/MC-01-Bracket-Rev-A.step","Checks":"inspection-camera-bracket/MC-01-Verification-Rev-A.csv"}
  }
];
