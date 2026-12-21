# AI judgment and verification

## Where AI assisted
- Proposed a reproducible cleaning sequence for duplicate IDs, city aliases and mixed timezone timestamps.
- Drafted SQL query patterns, dashboard structure and report narrative.
- Helped identify the key decision: distinguish increased order frequency from incremental contribution margin.

## How outputs were checked
- Recomputed row counts before and after deduplication and exclusions in pandas.
- Validated timestamp treatment using paired app/legacy examples where UTC and IST strings resolve to the same instant.
- Reconciled the contribution-margin formula to the supplied `cost_sheet.json` and hourly rider cost file.
- Calculated experiment outcomes at the assigned-customer level, including zero-order customers, and used Welch confidence intervals.
- Kept refund reversals as negative revenue while avoiding a second rider/packaging cost on reversal rows.

## One limitation / place AI could be wrong
The screenshots do not include the exact wording of the official 12 business questions or all randomisation/exposure instructions. The 12 questions in this package are explicitly provisional and must not be presented as the official question list. The experiment analysis also assumes assignment date marks treatment start and that every post-assignment order for a free_delivery customer was exposed. Confirm this against the complete brief and dataset semantics.

## Human review required
Review the official question list, confirm treatment eligibility/exposure rules, and verify the report's recommendation before submitting. AI-generated code and conclusions should be independently rerun and checked.
