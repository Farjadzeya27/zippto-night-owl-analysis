# Zippto Night Owl — India AI Open Round 2

## Status and important caveat
This repository is a reproducible working submission built from the supplied challenge ZIP. The screenshots shared in chat show the M1–M7 requirements but do **not** show the official wording of the 12 business questions. Therefore `outputs/provisional_12_question_answers.csv` contains 12 analyst-defined questions and working answers, **not the official answer key**. Replace/align these once the full Problem statement is available.

## Executive finding
Across 00:00–04:00 IST, the analysed night window has **₹-854,134 net contribution margin** across **29,343 delivered night orders**, approximately **₹-29.11 per delivered night order** after refund reversals. Non-night contribution margin is positive. The evidence does not support running the full late-night service unchanged.

The free-delivery experiment increased orders per assigned customer by **0.129** (95% CI 0.064 to 0.195) but reduced contribution margin per assigned customer by **₹14.48** (95% CI ₹-20.61 to ₹-8.34). Do not interpret this as causal until the assignment and exposure checks in the full brief are confirmed.

## Data and methodology
- Input: `zippto_night_owl_v1.zip` from the official dataset release.
- Raw rows: 340,249. Deduplicated order IDs: 336,547. Analytical rows: 326,986 (test orders and cancellations excluded; refunds retained).
- City aliases normalized to Bengaluru, Mumbai, Gurugram and Hyderabad.
- `created_at` values ending in `Z` are parsed as UTC and converted to IST. Naive timestamps are interpreted as IST.
- Net revenue = 22% × (GMV − discount) + delivery fee.
- Contribution margin = net revenue − rider cost − packaging cost − allocated night store cost.
- Rider and packaging costs are charged on delivered orders only. Refund rows reverse revenue but do not create a second delivery cost.
- Night window = 00:00–03:59 IST. ₹2,300 store-night fixed cost is allocated across delivered orders at that night-enabled store on that IST date.

## Deliverables
- `data/cleaned_orders.csv.gz`: cleaned analytical fact table.
- `notebooks/clean_and_analyse.py`: reproducible cleaning pipeline.
- `sql/business_questions.sql`: 12 working SQL analyses.
- `dashboard/app.py`: Streamlit interactive dashboard.
- `outputs/`: data-quality log, KPI summaries, experiment readout, weekly night demand, forecast and working question-answer table.
- `reports/`: detailed report and one-page CFO memo.

## Run locally
```bash
pip install -r requirements.txt
streamlit run dashboard/app.py
```

## Dashboard deployment
Deploy `dashboard/app.py` to Streamlit Community Cloud from a public GitHub repository. The app expects `data/cleaned_orders.csv.gz` to be committed at the same repository-relative path.

## Final platform checklist
1. Public GitHub repository created after the brief unlock.
2. Dashboard URL is public and opens without login.
3. Report PDF is public and includes the CFO memo.
4. SQL/notebook is in the public repository.
5. Confirm the official 12 business questions against the full challenge brief before submission.
6. Re-run dashboard and SQL outputs after any definition changes.
