# RetailFlow roadmap

[Return to the project](../README.md) · [View the architecture](architecture.svg)

| Phase | Work | Evidence of completion |
| --- | --- | --- |
| 01 · Done | Repository and workspace | The offline checks pass in a clean checkout and the milestone is on GitHub. |
| 02 · Done | Business requirements and sources | Document the source license, table grains, keys and metric definitions with a worked example. |
| 03 | Docker infrastructure | Start local services from a clean environment and verify connectivity. |
| 04 | Local S3-compatible storage | Verify local storage and cleanup. AWS remains optional with a zero-spend budget. |
| 05 | Batch ingestion | A second extract handles new and changed records without duplicating orders. |
| 06 | Streaming | Recover a Kafka consumer from a Spark checkpoint and inspect a replay. |
| 07 | Data lake | Reconcile raw, accepted and rejected records in Bronze and Silver. |
| 08 | Warehouse and dbt | Build marts and reconcile order totals against source payments. |
| 09 | Airflow | Run a scheduled batch, retry a failure and backfill a date. |
| 10 | Testing and CI | Exercise integration and recovery cases on a pull request. |
| 11 | Power BI | Reconcile dashboard measures with SQL and label simulated data. |
| 12 | Portfolio | Publish reproducible setup steps, measured results and a walkthrough. |

## Phase 2 starting point

Suppose order A has three items and two payments, one for 70 and one for 30 in the same currency. The recorded payment total is 100. Joining each payment to all three items and summing the result gives 300.

- Which fields identify an order, an item and a payment?
- At what level should each total be calculated before joining?
- What should happen to canceled orders, freight and partial payments?
- If the source has no update timestamp, how can a later run detect changed records?
- Which funnel metrics require simulated browsing sessions?

Record the decisions after inspecting the source. See the [Olist source analysis](source-model.md) and [metric definitions](metrics.md). Keep source files local and publish only supported findings and permitted samples.

## Working rhythm

Explain the tradeoff, build one small change, run the relevant checks and document the result. Review the Git diff before a milestone commit. Verify the published commit on GitHub before marking the milestone complete.
