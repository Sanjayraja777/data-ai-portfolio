# Merugu Sanjay Raja · Data analytics portfolio

Two analyses of public data address product and operations decisions. Each folder includes the data needed for offline analysis, SQL, Python, tests, a decision summary and a standalone interactive report.

| Business question | Evidence | Recommendation |
| --- | --- | --- |
| [Should a mobile game delay its first progress gate?](retention-experiment/) | Across 90,189 players, day-seven retention was 0.82 percentage points lower for the later gate. | Keep the existing gate while verifying the planned traffic split. |
| [Which hourly rental forecast should the operations team use?](bike-demand/) | A rolling median reduced test MAE by 19.3% against the previous-week baseline. | Use it for a first estimate and review likely overforecasts on unusual dates. |

## Results

[![The level 40 group had 0.82 percentage points lower day-seven retention.](retention-experiment/results/retention.svg)](retention-experiment/)

[![The day-type median had lower error than the previous-week forecast in all six test months.](bike-demand/results/monthly.svg)](bike-demand/)

## Explore

[Download the interactive reports](https://github.com/Sanjayraja777/data-ai-portfolio/raw/refs/heads/main/Sanjay_Raja_Analytics_Portfolio.html) and open the HTML file in a browser. Everything runs locally. In the retention report, compare day one with day seven and change the assumed assignment share. In the demand report, filter by month, day type and availability of exact weekly matches.

## Reproduce

From this folder, run the following commands with Python 3.10 or later and SQLite 3.25 or later. No third-party Python packages are required. On Windows, use `py` if that is your Python launcher.

```sh
python run_all.py
python retention-experiment/test_analysis.py -v
python bike-demand/test_analysis.py -v
```

The first command rebuilds both reports, their CSVs and the charts. The other commands verify the statistical calculations, date alignment and data quality checks. Individual folders work independently.

Each project credits its public data source and explains the limits of the findings. Both analyses use historical observations.


## Earlier projects

[Download the earlier AI and data analytics projects](Sanjay_Raja_AI_Data_Analytics_Portfolio.zip). The instructions below apply to the payment analysis inside that archive.

<details>
<summary>Payment Transaction Intelligence — setup and project notes</summary>

# Payment Transaction Intelligence

Portfolio project for Sanjay Raja | AI-assisted original implementation.

Investigate payment success rates across merchants, platforms and methods.

## Run locally

```bash
python -m pip install -r requirements.txt
python main.py
```

## Outputs

- `outputs/records.csv`: generated source data
- `outputs/kpi_summary.csv`: SQL query results
- `analysis.sql`: reproducible SQL aggregation

## Dashboard implementation guide

Build a Power BI matrix by merchant/platform/method, a success-rate KPI (SUM(success)/COUNT(transaction_id)), and a failure-reason bar chart. Failed value is attempted value, not proven lost revenue.

A native Power BI dashboard is not included.

## Data and limitations

All demonstration records are synthetic, generated with a fixed random seed. They are not company or customer records. Results demonstrate the workflow, not real-world business performance. Review and extend the code before presenting it in interviews.

</details>
