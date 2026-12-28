# Databricks notebook source
# MAGIC %md
# MAGIC # Quality checks for the included synthetic fixture
# MAGIC Run the pipeline first with `nyc311_synthetic.csv`, then run all cells here.
# MAGIC Run the pipeline and these checks a second time to verify the same expected results on rerun.

# COMMAND ----------

import re
from pyspark.sql import functions as F

dbutils.widgets.text("catalog", "", "Workspace catalog")
dbutils.widgets.text("schema", "default", "Schema")

# COMMAND ----------

catalog = dbutils.widgets.get("catalog").strip()
schema = dbutils.widgets.get("schema").strip()
for value in (catalog, schema):
    if not re.fullmatch(r"[A-Za-z0-9_-]+", value):
        raise ValueError(f"Invalid SQL identifier: {value!r}")
prefix = f"`{catalog}`.`{schema}`"
bronze = spark.table(f"{prefix}.nyc311_bronze")
quarantine = spark.table(f"{prefix}.nyc311_quarantine")
silver = spark.table(f"{prefix}.nyc311_silver")
gold = spark.table(f"{prefix}.nyc311_gold_daily")

assert bronze.count() == 10, "Expected ten fixture input rows."
assert bronze.filter(~F.col("_source_file").endswith("/nyc311_synthetic.csv")).count() == 0, \
    "Run the pipeline with the synthetic fixture before these checks."
assert quarantine.count() == 4, "Expected four quarantined rows."
assert {row.rejection_reason for row in quarantine.select("rejection_reason").collect()} == {
    "missing request ID", "invalid creation timestamp", "invalid closure timestamp", "closure precedes creation"
}
assert silver.count() == 5, "Expected five unique valid requests."
assert {row.request_id for row in silver.select("request_id").collect()} == {
    "1001", "1002", "1003", "1007", "1008"
}
assert silver.select("request_id").distinct().count() == silver.count()
assert silver.filter(F.col("closure_hours") < 0).count() == 0
assert silver.filter(F.col("closed_at").isNull()).count() == 2
durations = {row.request_id: row.closure_hours for row in silver.select("request_id", "closure_hours").collect()}
assert durations == {"1001": 2.0, "1002": None, "1003": 24.0, "1007": 0.5, "1008": None}
totals = gold.agg(
    F.sum("request_count").alias("requests"),
    F.sum("with_closure_timestamp").alias("closed"),
    F.sum("without_closure_timestamp").alias("open"),
).first()
assert (totals.requests, totals.closed, totals.open) == (5, 3, 2)
print("All synthetic fixture checks passed. Rerun the pipeline and checks to verify repeatability.")
