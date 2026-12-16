# Day-ahead bike rental forecasting

**Decision.** Use the median for the same hour and workday type over the past 28 calendar days as a starting estimate. The method had the smallest validation error. It also beat the previous-week baseline in all six subsequent months, although it tended to overforecast.

![Monthly errors for the baseline and day-type forecast, July through December 2012](results/monthly.svg)

[Download the interactive report](https://github.com/Sanjayraja777/data-ai-portfolio/raw/refs/heads/main/bike-demand/report.html) · [Forecast SQL](forecasts.sql) · [Scorecard](results/scores.csv) · [Daily audit](results/daily_audit.csv)

## Out-of-time comparison

The first half of 2012 determined the choice of method by lowest mean absolute error (MAE). The second half tested the selected rule. Each new day uses the history available through the previous day. The 2011 data supplies the initial lookback period.

| Method | Jan–Jun MAE | Jul–Dec MAE | Jul–Dec WAPE | Jul–Dec bias |
| --- | ---: | ---: | ---: | ---: |
| Previous week, same hour | 57.92 | 62.95 | 24.77% | +7.56 |
| Median of matching weekdays and hours over 28 days | 47.29 | 52.59 | 20.70% | +19.27 |
| Median of matching day types and hours over 28 days | **45.55** | **50.79** | **19.99%** | +18.04 |

The test contains 4,376 observed hours and 1,111,901 rentals. Using unrounded errors, the selected method reduced MAE by **19.3%** against the weekly baseline. Positive bias means the forecast ran high. An average overprediction of 18.04 rentals per hour could matter if excess capacity is expensive. The weekly method had lower absolute bias.

The largest mean absolute error on a fully observed test day occurred on 26 December, at 203.79 rentals per hour. Check holiday schedules and known disruptions before using this forecast for staffing. The dataset measures completed rentals. It cannot quantify unmet demand or guide station-level rebalancing by itself.

## Data and forecast checks

1. Reconcile each hourly total with casual plus registered rentals. Validate the calendar and enforce a unique date and hour. The observed file contains 17,379 rows. Of 17,544 calendar slots, 165 lack a record. Missing slots stay unknown.
2. Join each target to matching hours in the previous 28 days. A fixed row offset can drift when hours are missing. Use calendar dates for all weekly comparisons. Workdays exclude holidays and weekends.
3. Aggregate only historical counts. Same-day weather, casual and registered totals never enter the predictors. SQLite calls a Python median aggregate. Use the Python runner for the SQL file.
4. Substitute the matching weekday median for a missing weekly observation, then the day-type median if needed. In the test period, 39 hours used a substitute. On the other [4,337 exact pairs](results/exact_pairs.csv), MAE fell from 63.17 to 50.77, a 19.6% reduction. The conclusion survives this exclusion.

MAE averages absolute hourly residuals. WAPE divides total absolute error by total observed rentals. Bias averages forecast minus observed rentals. MAE and bias are in rentals per hour. All forecasts are retrospective.

## Reproduce

Run `python analyze.py` followed by `python test_analysis.py -v` in this folder. Open `report.html` locally to filter held-out dates. The [forecast log](results/forecasts.csv) includes predictions, the last source date, workday status, the number of matching day-type records and the fallback flag. [Monthly results](results/monthly.csv) cover both time periods.

## Data credit

H. Fanaee-T (2013), [Bike Sharing](https://doi.org/10.24432/C5W894), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The original [hour.csv](data/hour.csv) comes from a [public copy hosted by Udacity](https://github.com/udacity/deep-learning/blob/master/first-neural-network/Bike-Sharing-Dataset/hour.csv). The forecasts, aggregations and displays are derived work. Source SHA-256 `e03de4ee4ef4dc376ac6e04bf829673c6269e8eba5c60fa121640fa2f829504f`.
