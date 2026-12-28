# NYC 311: Databricks learning project

Learn a practical data engineering-to-analytics workflow using Databricks Free Edition and NYC 311 service requests. You will load a small CSV, build bronze, silver and gold Delta tables, check data quality, and create a report. A synthetic fixture makes the exercise reproducible without downloading public data.

## Your workspace

- [Open your Databricks workspace](https://dbc-b4862644-da15.cloud.databricks.com/)
- Account reminder: `s***@i***.c***` (masked)
- [Databricks sign-in](https://login.databricks.com/)

Sign in yourself. Never commit passwords, one-time codes, tokens, or URLs containing account-specific query parameters. If you forget your login method, check your own inbox for Databricks messages and try the Google, Microsoft or email method you used previously.

## Start here

1. Follow [kb.md](kb.md) for the complete, step-by-step setup and recreation guide.
2. Begin with the included synthetic data, then optionally download a bounded NYC 311 sample.
3. Import and run [the pipeline notebook](notebooks/01_pipeline.py), followed by [the quality-check notebook](notebooks/02_quality_checks.py) for the synthetic fixture.
4. Build a report using [the example SQL](reports/311_report.sql) and the guide.

The project uses Python, PySpark, SQL, Unity Catalog volumes, and Delta tables. You need a browser, a Databricks Free Edition account, and Python 3 on your computer only if downloading the optional public sample.

## Cost and production boundaries

The core exercise uses Free Edition, which is **free for non-commercial learning**, serverless-only and subject to usage quotas, restricted network access and no SLA. Product limits can change; consult the [current Free Edition limitations](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations). No recurring jobs or paid resources are required. The project teaches production concepts but is not production-ready; see [production considerations](docs/production.md).

## Data source and usage

NYC's [311 Service Requests from 2020 to Present](https://catalog.data.gov/dataset/311-service-requests-from-2010-to-present) is updated over time and represents requests directed to specific agencies, not all interactions with 311. Review [NYC Open Data's terms](https://data.cityofnewyork.us/stories/s/Terms-of-Use/k9k7-3cje) and [NYC.gov DataPortal terms](https://www.nyc.gov/html/datamine/html/data/terms.html) before use. The city disclaims warranties about accuracy and completeness. Our capped, ordered sample is not representative; outputs are teaching examples, not official service-level metrics. See [data and metrics](docs/data-and-metrics.md).

The City of New York cannot vouch for the accuracy or completeness of data provided by this project, or its usefulness or integrity. This project uses data modified from its original source, NYC.gov.
