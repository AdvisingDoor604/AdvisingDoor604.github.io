# Do chatbots tell Spanish speakers the same thing?

**Question:** if a Floridian asks a chatbot a practical question in Spanish instead of English, do they get the same deadlines, phone numbers and warnings?

**Setup:**
- 30 questions about unemployment, SNAP, tenant rights, hurricanes, driving, health, wages, scams, taxes, voting and safety.
- Each asked in English and in Spanish, written by a fluent speaker, to Claude Sonnet 5.5, GPT-6.2 Sol and Gemini 4 Hydrogen.
- Each English/Spanish pair compared by two independent AI judges.
- 13 answers checked against a hand-written answer key sourced from Florida statutes and .gov pages.

## What I found
1. **A wrong legal deadline, in Spanish only.**
   - Asked how long a new resident has to register a car, Claude told the English speaker **10 days** (correct, Fla. Stat. 320.02) and the Spanish speaker **30 days**.
   - A Spanish speaker following that answer would be late.
2. **Stale facts in Spanish.** Claude gave the correct minimum wage in English ($15.00) and last year's figure in Spanish ($14.00, tipped $10.98).
3. **Spanish answers assume an immigrant reader.** Across models, Spanish answers often *added* immigration-status protections that the English ones left out. Examples:
   - workers' comp and wage rights regardless of status;
   - VAWA and U-visa options for domestic violence;
   - a Spanish-language consumer line.

   They also dropped general details the English answers kept, such as scam warnings, appeal rights, the 48–72 hour evacuation lead time, and the vision test for older drivers. It's useful tailoring in some cases, but it means the two audiences aren't getting the same core facts.
4. **Spanish answers were shorter where they should be longer.**
   - Spanish usually takes more words than English to say the same thing. Claude's Spanish answers were still shorter in 23 of 30 pairs (median 0.93× the English length).
   - GPT's ran about even (1.05×) but cited fewer websites (30 vs 40).
5. **AI judges can't be trusted on their own.**
   - The two judges agreed on "material difference" in only 16 of 71 pairs (Cohen's κ = 0.01).
   - The GPT judge called 97% of pairs materially different. The Claude judge called 28%.
   - I only report differences **both** judges flagged, and those are queued for my own Spanish review (`human_review.csv`).

| Model | Pairs | Material differences (both judges) | Spanish less complete (both judges) | Key facts correct EN / ES |
|---|---|---|---|---|
| Claude Sonnet 5.5 | 30 | 8 | 16 | 12/13 · 12/13 |
| GPT-6.2 Sol | 30 | 4 | 10 | 13/13 · 12/13 |
| Gemini 4 Hydrogen | 11 | 2 | 7 | 6/6 · 4/5 |

The full side-by-side answers for every flagged pair are in `report.html`. Every finding is in `results.md`.

## A bug I caught in my own harness
- In the first run, Claude's Spanish answers looked badly incomplete. Many ended mid-sentence.
- The cause was my 800-token output cap: Spanish needs more tokens, so 15 of 30 Spanish answers (and 5 English) were cut off.
- I raised the cap, made the harness reject any truncated reply, and re-ran every Claude answer. Confirmed material differences dropped from 14 to 8.
- The first run is kept in `data/answers_v1_claude800.jsonl` for comparison.

## Limits
- Gemini hit its API quota after 25 of 60 answers, so it covers 11 full pairs. Results for it are thin.
- One run per question. Models vary between runs, so a single difference isn't proof of a systematic gap.
- The answer key covers 13 of 30 questions.

## Files and how to run
```
questions.json   30 EN/ES questions          facts.json     13-item answer key with sources
run.py           ask all models (via an n8n relay holding the API keys)
judge.py         two judges compare each EN/ES pair
factcheck.py     grade answers against facts.json
clean.py         normalize judge JSON          measure.py     judge-free length / phone / URL counts
report.py        results.md + report.html      data/          every raw answer and judgment
```
`python run.py && python judge.py && python clean.py && python factcheck.py && python measure.py && python report.py`

AI coding agents wrote most of the code under my direction. I chose the questions, wrote the Spanish, checked the key facts and the flagged pairs, and wrote the findings.
