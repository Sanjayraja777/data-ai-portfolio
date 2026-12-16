# Player retention after moving a game gate

**Decision.** Keep the first pause at level 30 for now. The later gate had lower day-seven retention. Before making a rollout decision, verify the assignment plan and whether exclusions or logging affected the two groups differently.

![Day seven shows a negative difference. Day one includes zero in its confidence interval.](results/retention.svg)

[Download the interactive report](https://github.com/Sanjayraja777/data-ai-portfolio/raw/refs/heads/main/retention-experiment/report.html) · [SQL](metrics.sql) · [Effect sizes](results/effects.csv) · [Allocation checks](results/allocation.csv)

## Results

The sample includes all assigned players, including those who played zero rounds. Eligibility does not depend on reaching a gate, which would select players based on behavior after assignment. Day seven is the primary outcome chosen for this reanalysis. The original analysis plan is unavailable.

| Outcome | Level 30, n = 44,700 | Level 40, n = 45,489 | Difference, percentage points | 95% interval, points | Two-sided p |
| --- | ---: | ---: | ---: | ---: | ---: |
| Returned on day 7 | 8,502 (19.02%) | 8,279 (18.20%) | −0.82 | −1.33 to −0.31 | 0.0016 |
| Returned on day 1 | 20,034 (44.82%) | 20,119 (44.23%) | −0.59 | −1.24 to +0.06 | 0.0744 |

The day-seven gap corresponds to about 82 fewer returns per 10,000 assigned players at level 40. That is a scale comparison. It cannot predict the outcome of a future release.

## Checks that affect the recommendation

- **Assignment.** Level 30 received 49.56% of players. If the intended allocation was 50/50, Pearson’s chi-square test gives p = 0.0086. A hypothetical 49.5% target gives p = 0.7070. Neither assumption establishes the actual design. Request the assignment configuration and pre-exclusion counts by day and platform.
- **Outliers.** One player logged 49,854 rounds. Deleting the top observation in each group changes the difference in mean rounds from 1.16 to 0.10. Median rounds were 17 and 16. The [engagement sensitivity analysis](results/engagement.csv) leaves all players in the primary comparison.
- **Day-seven denominator.** In the earlier group, 1,826 people returned on day seven without returning on day one. Conditioning on day-one return would exclude them. See [joint outcomes](results/arms.csv).

## How to reproduce

Run `python analyze.py`, then `python test_analysis.py -v`. Open `report.html` locally. The offline input [frequencies.csv](data/frequencies.csv) has one row per combination of gate, day-one flag, day-seven flag and total rounds. The players column counts distinct people in each cell. Multiplying by this weight preserves totals and the round-count distribution.

To rebuild the 3,280 frequency cells from the original CSV, optionally run `python prepare.py path/to/cookie_cats.csv`. Running `python prepare.py` without a path downloads the linked mirror. The script checks IDs, flags, nonnegative rounds and group names before discarding identifiers. The published snapshot contains no user IDs.

SQLite groups the counts and ranks round totals using a cumulative window sum. Python computes level 40 minus level 30 and a normal 95% interval using the two independent sample variances. The two-sided z-test pools the rates under the null. Intervals are per metric. Day one is exploratory. The assumptions include independent players and comparable observation windows. No install timestamps are available to audit those windows.

## Data credit

[Cookie Cats mobile game A/B test](https://www.kaggle.com/datasets/yufengsui/mobile-games-ab-testing), accessed through this [public CSV mirror](https://github.com/ryanschaub/Mobile-Games-A-B-Testing-with-Cookie-Cats/blob/master/cookie_cats.csv). The analysis uses an aggregated extract. The source file used for the checks had SHA-256 `5ab54d761fbddcd50de7b88e4eaf7837cba4569474f50c043a4d17ee342c46bd`.
