# Working on RetailFlow

Amir is learning data engineering by building this project in stages. Start with
README.md and docs/roadmap.md. Explain each design decision briefly, using one
retail example and a check he can repeat in the VS Code terminal.

## Milestones

- Work on the phase Amir requests. Keep future components labeled as planned.
- Check git status and the latest CHANGELOG.md entry. Preserve unrelated edits.
- For pipeline changes, describe the grain, key, retry behavior, and how to detect
  missing or duplicated records. Test a failure or replay case when applicable.
- Keep README.md, docs/roadmap.md and CHANGELOG.md consistent with verified progress.
  Update the diagram when the architecture changes.
- End each phase with a short summary, a reproducible check and one interview question.

## Verification and Git

- Run the setup suite from the repository root. On Windows use
  `python -B -m unittest discover -s tests -v`. On Linux use
  `python3 -B -m unittest discover -s tests -v`. Run affected component tests too.
- Stage only milestone files. Read `git diff --cached` and run
  `git diff --cached --check` before a conventional commit such as
  `docs: define the order item grain`.
- For authorized publishing, confirm origin is Amir-kholosy/RetailFlow on GitHub,
  push the verified milestone to the intended branch, then compare local and remote
  commit IDs. Never force push. If histories diverge, preserve both and report it.
- Keep .env, keys, datasets, cached reports and runtime state local. Use fabricated
  examples in docs. Never print credentials or commit a real connection string.
- Local checks require no cloud resources. Before provisioning services, explain
  the resources, expected cost and cleanup steps and get Amir's go-ahead.
