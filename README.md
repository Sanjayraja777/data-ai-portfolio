# Merugu Sanjay Raja · Data analytics portfolio

I use SQL and Python to investigate payment failures, evaluate product changes and forecast demand. Each project includes public data, reproducible code, tests and an interactive report.

[LinkedIn](https://www.linkedin.com/in/sanjay-raja-8a9b9b3ab/) · [Download the retention and forecasting reports](https://github.com/Sanjayraja777/data-ai-portfolio/raw/refs/heads/main/Sanjay_Raja_Analytics_Portfolio.html) · [Download the UPI dashboard](https://github.com/Sanjayraja777/upi-payment-reliability/raw/refs/heads/main/dashboard.html)

## Project guide

| Project | Question | Explore the work |
| --- | --- | --- |
| [UPI payment reliability](https://github.com/Sanjayraja777/upi-payment-reliability#readme) | Which three banks should a payments team review first? | [SQL](https://github.com/Sanjayraja777/upi-payment-reliability/blob/main/analysis.sql) · [Ranked banks](https://github.com/Sanjayraja777/upi-payment-reliability/blob/main/results/ranked.csv) |
| [Player retention A/B test](retention-experiment/) | Did players return more often when the game delayed its first gate? | [SQL](retention-experiment/metrics.sql) · [Confidence intervals](retention-experiment/results/effects.csv) |
| [Bike rental demand forecasting](bike-demand/) | Can a rolling median beat last week’s hourly count? | [SQL](bike-demand/forecasts.sql) · [Forecast scores](bike-demand/results/scores.csv) |

## UPI payment reliability

A bank with a low failure rate can still account for many failed payments when it handles high volumes. Among the 50 sending banks in NPCI’s August 2025 data, the three with the highest estimated technical decline counts accounted for **51.4%** of those declines. The three with the highest rates accounted for **27.9%**.

[![Three-bank review coverage by count and rate for remitters and beneficiaries.](https://raw.githubusercontent.com/Sanjayraja777/upi-payment-reliability/main/results/coverage.svg)](https://github.com/Sanjayraja777/upi-payment-reliability#readme)

I would start with **Bank of India, State Bank of India and Union Bank of India** to investigate the largest number of affected sending attempts. The monthly data cannot establish why those payments failed.

## Player retention A/B test

Among **90,189 players**, day-seven retention was **19.02%** for the group assigned a gate at level 30 and **18.20%** for the group assigned a gate at level 40. I would check the planned traffic split before recommending a rollout. The group sizes look unusual if the intended split was 50/50.

[![Day-seven retention was 0.82 percentage points lower with the later gate. The day-one interval included zero.](retention-experiment/results/retention.svg)](retention-experiment/)

## Bike rental demand forecasting

I tested three day-ahead forecasts using **17,379 hourly observations**. A 28-day median by hour and day type reduced mean absolute error from **62.95 to 50.79 rentals per hour** across 4,376 test hours. That’s a **19.3% reduction** against the previous-week baseline. The median still tended to overforecast, so I would review unusual dates before using it for staffing.

[![The day-type median beat the previous-week baseline in every test month from July to December 2012.](bike-demand/results/monthly.svg)](bike-demand/)

## Run the projects

Download the HTML reports above and open them locally in a browser. Use the filters to compare return windows, test different traffic splits or see how forecast error varies by month.

To reproduce the retention and forecasting analyses, run these commands from the root of this repository with Python 3.10+ and SQLite 3.25+. Both projects use the Python standard library.

```sh
python run_all.py
python retention-experiment/test_analysis.py -v
python bike-demand/test_analysis.py -v
```

The first command rebuilds the reports, CSVs and charts. The next two run nine tests. The UPI analysis has its own [repository and setup instructions](https://github.com/Sanjayraja777/upi-payment-reliability#reproduce).

## Earlier projects

[Download the earlier AI and data analytics projects](Sanjay_Raja_AI_Data_Analytics_Portfolio.zip). The instructions below apply to the payment analysis inside that archive.

<details>
<summary>Payment Transaction Intelligence — setup and project notes</summary>

### Payment Transaction Intelligence

Portfolio project for Sanjay Raja | AI-assisted original implementation.

Investigate payment success rates across merchants, platforms and methods.

#### Run locally

```bash
python -m pip install -r requirements.txt
python main.py
```

#### Outputs

- `outputs/records.csv`: generated source data
- `outputs/kpi_summary.csv`: SQL query results
- `analysis.sql`: reproducible SQL aggregation

#### Dashboard implementation guide

Build a Power BI matrix by merchant/platform/method, a success-rate KPI (SUM(success)/COUNT(transaction_id)), and a failure-reason bar chart. Failed value is attempted value, not proven lost revenue.

A native Power BI dashboard is not included.

#### Data and limitations

All demonstration records are synthetic, generated with a fixed random seed. They are not company or customer records. Results demonstrate the workflow, not real-world business performance. Review and extend the code before presenting it in interviews.

</details>
