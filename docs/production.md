# From learning project to production

Free Edition is a non-commercial, quota-limited learning environment with restricted networking and no SLA. It does not provide all enterprise administration, network or security features. Check the [current product limitations](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations) before relying on any feature. Production use requires an appropriately licensed and governed platform; paid features and cloud costs depend on the chosen account and configuration.

| Topic | This exercise | Production considerations |
|---|---|---|
| Ingestion | Manual bounded CSV upload and full snapshot replacement | Managed ingestion, incremental loads, retries, source contracts, late data, recovery, and lineage |
| Orchestration | Manually run notebooks | Managed jobs, explicit dependencies, schedules, alerts, backfills, and service ownership |
| Data quality | Fixture assertions and quarantine table | Versioned contracts, thresholds, monitoring, quarantine review, and incident response |
| Environments | One learning workspace and schema | Separate development, test and production environments; infrastructure as code and deployment approvals |
| Security | No secrets in the repository | Least-privilege identities, managed secrets, network controls, auditing, and data classification |
| Governance | Source and metric documentation | Ownership, access policies, retention, privacy review, lineage, and change management |
| Reliability | Manual reruns and learning tables | Atomic/idempotent incremental writes, recovery, SLAs, observability and disaster recovery |
| Cost | Free Edition limits; no schedules | Budgets, usage monitoring, lifecycle controls, and cloud/compute/storage cost estimates |

Jobs can be explored later only if your current edition and quotas allow them; do not enable a recurring schedule for this exercise by default. Some enterprise controls above are unavailable in Free Edition. Do not assume a capability, free quota, or cost will remain unchanged.

## Suggested next exercises

1. Change the synthetic fixture to introduce a new invalid timestamp and explain the quarantine result.
2. Compare closure timestamps and source statuses, documenting why they need not agree.
3. Explore a wider, bounded public-data period and record the changed query and snapshot checksum. Keep size and quotas in mind.
4. Write a data contract and a deployment checklist for a hypothetical production version; do not place real credentials in either.
