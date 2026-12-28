# Knowledge base: recreate the NYC 311 project

Follow the numbered sections in order. The first run uses the committed **synthetic fixture**, so it requires no external data download. Steps that write to your workspace are performed by you. The notebook overwrites tables beginning with `nyc311_` in the schema you choose: use a learning schema with no existing tables of those names.

## 1. Understand the goal

The pipeline simulates a small service-operations analysis:

1. **Bronze:** preserve the selected CSV columns and input path in a Delta table.
2. **Silver:** parse and normalize records, quarantine invalid rows, and select one record per request.
3. **Gold:** aggregate requests and closure timing for a simple report.

The fixture contains intentionally bad and duplicate rows. The [data and metrics guide](docs/data-and-metrics.md) defines exactly what the numbers mean.

## 2. Open the workspace

1. Open the [workspace link in the README](README.md#your-workspace) and sign in yourself. The masked email is only a reminder; use your full email privately at the official sign-in page if needed.
2. Confirm you are in Databricks Free Edition and that serverless compute is available. If your quota is exhausted, wait for the applicable reset. Free Edition is for non-commercial learning, not production.
3. In the workspace sidebar, open **Catalog**. Note your workspace catalog name and an existing schema you can write to, such as `default`. Do not assume the catalog name is `main`. The notebooks accept catalog and schema names made up of letters, numbers, underscores, and hyphens.
4. Ensure that the chosen schema does not already contain tables named `nyc311_bronze`, `nyc311_quarantine`, `nyc311_silver`, or `nyc311_gold_daily`: the pipeline replaces them.

## 3. Create a volume and upload the fixture

1. Open **New > Notebook**, choose Python, and attach serverless compute if prompted.
2. Run the following in a cell after replacing the two placeholders with your actual catalog and schema names. Keep the backticks, and do not enter angle brackets:

   ```python
   spark.sql("CREATE VOLUME IF NOT EXISTS `<catalog>`.`<schema>`.nyc311_files")
   ```

3. Download or clone this repository to your computer. Locate `data/fixtures/nyc311_synthetic.csv`.
4. In Databricks, choose **New > Add or upload data > Upload files to a volume**. Select the CSV and the `nyc311_files` volume inside your catalog and schema. Complete the upload.
5. In Catalog, open that volume and confirm the filename. Its path will be `/Volumes/<catalog>/<schema>/nyc311_files/nyc311_synthetic.csv` with your own catalog and schema substituted. Use the actual path shown by your workspace if it differs.

These steps follow Databricks' [CSV import tutorial](https://docs.databricks.com/aws/en/getting-started/import-visualize-data). Outbound internet is restricted on Free Edition compute, so upload from your computer rather than downloading inside the notebook.

## 4. Import and run the pipeline

1. In the workspace sidebar, open **Workspace**, choose a folder you can edit, and use its menu to select **Import**. Import `notebooks/01_pipeline.py` from your local repository as a notebook. If the interface offers a choice, use **File**. Repeat for `notebooks/02_quality_checks.py`.
2. Open `01_pipeline`, connect serverless compute and run its first executable cell to create three widgets. Fill them in:
   - `catalog`: your workspace catalog name.
   - `schema`: the learning schema, for example `default`.
   - `input_path`: the complete volume path to `nyc311_synthetic.csv` from section 3.
3. Run all cells. The notebook fails visibly for an invalid path, unexpected columns or an empty input. Successful fixture output shows **10 bronze rows, 4 quarantined rows, 1 valid duplicate removed, and 5 silver requests**. The final display shows gold aggregates.
4. In Catalog, inspect the four `nyc311_` tables. Bronze preserves strings; quarantine explains invalid rows; silver has typed timestamps and unique request IDs; gold aggregates silver. Rerunning the pipeline replaces those tables, so do not point it at tables used by other projects.

## 5. Check correctness and rerun

1. Open `02_quality_checks`, connect serverless compute, run its first executable cell to create the widgets, and set `catalog` and `schema` to the same values. Run all cells. It expects the synthetic fixture and reports `All synthetic fixture checks passed`.
2. Run `01_pipeline` again with the same fixture, then rerun the quality checks. Both runs should produce the same expected row counts, IDs, durations, and aggregate totals.
3. Investigate any failure rather than skipping it. For example, inspect the quarantine table:

   ```sql
   SELECT rejection_reason, COUNT(*) AS rows
   FROM `<catalog>`.`<schema>`.nyc311_quarantine
   GROUP BY rejection_reason;
   ```

Replace the identifiers before running in a SQL notebook or SQL editor.

On your computer, you can also check the downloader and Python syntax from the repository root:

```bash
python3 -m unittest discover -s tests -v
python3 -m py_compile scripts/download_nyc311.py notebooks/01_pipeline.py notebooks/02_quality_checks.py tests/test_download_nyc311.py
```

These local checks do not replace running the PySpark quality notebook in Databricks.

## 6. Build a report

1. Open [reports/311_report.sql](reports/311_report.sql) locally. In a Databricks SQL notebook or SQL editor, run the `SET TIME ZONE 'UTC'` statement first. Copy a query and replace `<catalog>` and `<schema>` with the same names used above.
2. Run the borough and complaint-type queries. Use **+ > Visualization** or the visualization control in the result area to create bar charts. UI labels may change.
3. Run the hourly query and plot requests by hour. The default sample covers only one day, so the daily query gives only one point and cannot show a multi-day trend.
4. Run the closure-summary query and describe its numerator and denominator using [data and metrics](docs/data-and-metrics.md). Open requests and invalid records need distinct treatment.
5. Save your notebook. A Databricks dashboard is an optional next exercise; the notebook report is the required path.

## 7. Optional: use actual public data

On your computer, from the repository root, run:

```bash
python3 scripts/download_nyc311.py
```

The script queries at most 5,000 NYC 311 requests created on January 1, 2024, and writes the CSV and metadata to ignored `data/raw/`. It refuses to overwrite an existing snapshot. Keep the CSV and its metadata together; the SHA-256, retrieval time, query, and row count identify that snapshot. To download a fresh version, first move both files elsewhere. The data source can revise historical records, so the same query later may yield different results.

Upload `data/raw/nyc311-2024-01-01.csv` to the same volume, change the pipeline's `input_path`, and rerun it. The fixture-specific quality notebook is not applicable to public data: inspect quarantine, counts and results instead. The snapshot is capped and ordered by ID; it is **not** a representative sample of all requests. The downloader is subject to the source service's availability and rate limits. See [data and metrics](docs/data-and-metrics.md) for source terms and limitations.

## 8. Troubleshoot and clean up

- **Cannot sign in:** use the [official sign-in page](https://login.databricks.com/); search your own inboxes for Databricks messages or try the original sign-in provider. Do not share codes or passwords.
- **Quota or compute unavailable:** check the [current Free Edition limits](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations) and retry after reset.
- **Volume or table permission denied:** check the catalog/schema selection and privileges. See the [official volume upload tutorial](https://docs.databricks.com/aws/en/getting-started/import-visualize-data).
- **Download failure:** retry later; the downloader does not require credentials, and the synthetic fixture remains usable. If an incomplete local file exists after a filesystem error, inspect and move it before retrying.
- **Wrong path, schema, or column names:** check the widget values and CSV header against [data and metrics](docs/data-and-metrics.md). Re-upload the file if necessary.
- **Cleanup:** when finished, delete only the four `nyc311_` tables and `nyc311_files` volume you created, using Catalog's UI. Confirm their names and contents before deletion; deleting a volume also removes its files. Remove local `data/raw/` snapshots only if you no longer need exact replay.

For production adaptations and optional next exercises, read [production considerations](docs/production.md).
