# Databricks notebook source
# MAGIC %md
# MAGIC # NYC 311 learning pipeline
# MAGIC Run on serverless compute. Configure the catalog, schema, and uploaded CSV path in the widgets.
# MAGIC Tables prefixed `nyc311_` in the selected schema are replaced on every run.

# COMMAND ----------

import re
from pyspark.sql import Window, functions as F

dbutils.widgets.text("catalog", "", "Workspace catalog")
dbutils.widgets.text("schema", "default", "Schema")
dbutils.widgets.text("input_path", "", "CSV path in a Unity Catalog volume")

# COMMAND ----------

catalog = dbutils.widgets.get("catalog").strip()
schema = dbutils.widgets.get("schema").strip()
input_path = dbutils.widgets.get("input_path").strip()
for label, value in (("catalog", catalog), ("schema", schema)):
    if not re.fullmatch(r"[A-Za-z0-9_-]+", value):
        raise ValueError(f"{label} must be a simple SQL identifier; got {value!r}")
if not input_path.startswith("/Volumes/") or not input_path.lower().endswith(".csv"):
    raise ValueError("input_path must be the full /Volumes/... path to the uploaded CSV.")

spark.sql("SET TIME ZONE 'UTC'")
prefix = f"`{catalog}`.`{schema}`"
columns = [
    "unique_key", "created_date", "closed_date", "agency",
    "complaint_type", "status", "borough",
]

# COMMAND ----------

# Read all fields as strings so malformed values can be inspected.
raw = (spark.read.option("header", True).option("mode", "FAILFAST")
       .csv(input_path))
if raw.columns != columns:
    raise ValueError(f"Expected CSV columns {columns}, got {raw.columns}")
if not raw.take(1):
    raise ValueError("Input CSV contains no data rows.")
bronze = raw.withColumn("_source_file", F.lit(input_path))
bronze.write.format("delta").mode("overwrite").option("overwriteSchema", "true").saveAsTable(
    f"{prefix}.nyc311_bronze"
)

# COMMAND ----------

def nonempty(name):
    value = F.trim(F.col(name))
    return F.when(value == "", None).otherwise(value)


def category(name):
    return F.coalesce(F.upper(nonempty(name)), F.lit("UNKNOWN"))


parsed = bronze.select(
    nonempty("unique_key").alias("request_id"),
    nonempty("created_date").alias("created_raw"),
    nonempty("closed_date").alias("closed_raw"),
    category("agency").alias("agency"),
    category("complaint_type").alias("complaint_type"),
    category("status").alias("status"),
    category("borough").alias("borough"),
    "_source_file",
)
timestamp_format = F.lit("yyyy-MM-dd'T'HH:mm:ss.SSS")
parsed = (parsed
    .withColumn("created_at", F.try_to_timestamp(F.col("created_raw"), timestamp_format))
    .withColumn("closed_at", F.try_to_timestamp(F.col("closed_raw"), timestamp_format)))
reason = (F.when(F.col("request_id").isNull(), "missing request ID")
    .when(F.col("created_at").isNull(), "invalid creation timestamp")
    .when(F.col("closed_raw").isNotNull() & F.col("closed_at").isNull(), "invalid closure timestamp")
    .when(F.col("closed_at") < F.col("created_at"), "closure precedes creation"))
checked = parsed.withColumn("rejection_reason", reason)
rejected = checked.filter(F.col("rejection_reason").isNotNull())
rejected.write.format("delta").mode("overwrite").option("overwriteSchema", "true").saveAsTable(
    f"{prefix}.nyc311_quarantine"
)

# Prefer the latest valid closure, then use all remaining fields as deterministic tie-breakers.
ordering = Window.partitionBy("request_id").orderBy(
    F.col("closed_at").desc_nulls_last(), F.col("created_at").desc(),
    F.col("agency"), F.col("complaint_type"), F.col("status"),
    F.col("borough"), F.col("created_raw"), F.col("closed_raw"),
)
valid = checked.filter(F.col("rejection_reason").isNull())
silver = (valid.withColumn("_rank", F.row_number().over(ordering))
    .filter(F.col("_rank") == 1)
    .drop("_rank", "rejection_reason")
    .withColumn("created_day", F.to_date("created_at"))
    .withColumn("closure_hours", (F.unix_timestamp("closed_at") - F.unix_timestamp("created_at")) / 3600.0))
silver.write.format("delta").mode("overwrite").option("overwriteSchema", "true").saveAsTable(
    f"{prefix}.nyc311_silver"
)

# COMMAND ----------

gold = (silver.groupBy("created_day", "borough", "complaint_type", "agency")
    .agg(
        F.count("*").alias("request_count"),
        F.count("closed_at").alias("with_closure_timestamp"),
        F.sum(F.when(F.col("closed_at").isNull(), 1).otherwise(0)).alias("without_closure_timestamp"),
        F.avg("closure_hours").alias("avg_closure_hours"),
    ))
gold.write.format("delta").mode("overwrite").option("overwriteSchema", "true").saveAsTable(
    f"{prefix}.nyc311_gold_daily"
)

print(f"Bronze: {bronze.count()} rows")
print(f"Quarantine: {rejected.count()} rows")
print(f"Valid duplicates removed: {valid.count() - silver.count()}")
print(f"Silver: {silver.count()} requests")
display(gold.orderBy(F.desc("request_count"), "borough"))
