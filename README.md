# RetailFlow

**Retail data engineering · Batch and streaming on AWS**

An order can have three items and two payments. A direct join produces six rows. How do we show the amount paid once, even if a job also replays the order?

RetailFlow will combine retail transactions and simulated shopping events to answer questions about sales, delivery and conversion. The project starts with the grain of each record and follows it from ingestion to a dashboard.

**Phase 1** · Project setup and offline checks are ready. The data pipelines and cloud resources are planned.

[Quick start](#quick-start) · [Architecture](#target-architecture) · [Roadmap](docs/roadmap.md) · [Changelog](CHANGELOG.md)

## Target architecture

![Planned path from order batches and Kafka events through S3 and Spark to dbt and Power BI](docs/architecture.svg)

- **Bronze** keeps the original records in S3 so a failed job can replay its inputs.
- **Silver** stores validated Parquet datasets in S3. Each dataset will have an explicit key and a rule for duplicate records.
- **Gold** holds reporting models in a PostgreSQL warehouse. dbt will build and test the tables that Power BI reads.

The source database and the warehouse have separate roles. Extracts read operational records. Reports query the warehouse. Airflow will schedule batch jobs while Spark Structured Streaming consumes Kafka events independently.

## Quick start

Phase 1 needs Git and Python 3.10 or newer. The checks use the standard library. No packages, Docker containers, datasets or cloud credentials are needed.

### Windows and VS Code

From an extracted ZIP, open PowerShell inside the folder containing this README. From a GitHub checkout, use the root of your clone. Run the checks and open the workspace.

```powershell
py -3 -B -m unittest discover -s tests -v
code RetailFlow.code-workspace
```

If the Python launcher is missing, use `python` in place of `py -3`. If the `code` command is unavailable, open the workspace file from **File → Open Workspace from File** in VS Code.

Inside VS Code, use **Terminal → Run Task → RetailFlow: Run setup checks** to repeat the checks. If the Windows launcher is unavailable, use the terminal command above with `python`.

### Linux or macOS

```bash
python3 -B -m unittest discover -s tests -v
code RetailFlow.code-workspace
```

The suite should finish with **OK**. It checks workspace paths, the local configuration template, Git exclusions and documentation links. It runs even before Git initialization.

## Project map

| Path | Purpose |
| --- | --- |
| [src/retailflow](src/retailflow/) | Python packages reserved for ingestion, streaming and processing |
| [infra](infra/) | Local infrastructure and AWS configuration |
| [airflow/dags](airflow/dags/) | Scheduled batch workflows |
| [warehouse/sql](warehouse/sql/) and [warehouse/dbt](warehouse/dbt/) | Warehouse DDL, dbt models and data tests |
| [bi](bi/) | Report templates and metric documentation |
| [tests](tests/) | Offline setup checks |
| [AGENTS.md](AGENTS.md) | Instructions for Codex sessions and milestone commits |

Local overrides can go in `.env` using [.env.example](.env.example) as a starting point. Phase 1 reads no environment file. Keep downloaded files under `data/` and keep credentials out of source control.

## Next milestone

[Phase 2](docs/roadmap.md) will evaluate the Olist dataset, define what one row represents in each source and decide which measures the data supports. Customer browsing events will be simulated and labeled separately.
