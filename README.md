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
