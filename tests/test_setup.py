"""Offline setup checks. No network, cloud credentials or third-party packages."""

import json
import re
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class SetupChecks(unittest.TestCase):
    def test_workspace_targets_the_repository(self):
        workspace = json.loads((ROOT / "RetailFlow.code-workspace").read_text("utf-8"))
        self.assertEqual(workspace["folders"], [{"path": "."}])
        tasks = workspace["tasks"]["tasks"]
        task = next(t for t in tasks if t["label"] == "RetailFlow: Run setup checks")
        self.assertEqual(task["options"]["cwd"], "${workspaceFolder}")
        for args in (task["args"], task["windows"]["args"]):
            self.assertIn("unittest", args)
            self.assertEqual(args[args.index("-s") + 1], "tests")

    def test_package_and_component_layout(self):
        for package in ["ingestion", "processing", "streaming"]:
            module = ROOT / "src" / "retailflow" / package / "__init__.py"
            self.assertTrue(module.is_file(), str(module))
        for name in ["airflow/dags", "warehouse/sql", "warehouse/dbt", "infra", "bi"]:
            self.assertTrue((ROOT / name).is_dir(), name)

    def test_local_config_has_no_cloud_defaults(self):
        settings = {}
        for line in (ROOT / ".env.example").read_text("utf-8").splitlines():
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            key, sep, value = line.partition("=")
            self.assertEqual(sep, "=")
            self.assertNotIn(key, settings)
            if re.search(r"PASSWORD|TOKEN|SECRET|ACCESS_KEY|PRIVATE_KEY", key.upper()):
                self.assertFalse(value.strip(), f"Remove the value of {key}")
            settings[key] = value.strip()
        self.assertEqual(settings["RETAILFLOW_ENV"], "local")
        for key in ["AWS_PROFILE", "AWS_REGION", "RETAILFLOW_BUCKET"]:
            self.assertEqual(settings[key], "")

    def test_git_excludes_local_files(self):
        cases = {
            ".env", ".env.local", ".aws/credentials", "secrets/local.json",
            "data/raw/order.json", "data/olist.zip", "warehouse/dbt/profiles.yml",
            "checkpoints/events/offsets/1", "bi/retail.pbix", "cache/sales.parquet",
        }
        # Use an isolated repository so a ZIP extraction works exactly like a clone.
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / ".gitignore").write_bytes((ROOT / ".gitignore").read_bytes())
            subprocess.run(["git", "init", "-q"], cwd=folder, check=True)
            # Pass paths directly to avoid Windows CRLF translation on stdin.
            paths = sorted(cases | {".env.example", "README.md"})
            result = subprocess.run(
                ["git", "check-ignore", "--no-index", "--", *paths],
                text=True, capture_output=True, cwd=folder, check=True,
            )
        self.assertEqual(set(result.stdout.splitlines()), cases)

    def test_documentation_links_and_diagram(self):
        for path in [ROOT / "README.md", ROOT / "docs/roadmap.md"]:
            for target in re.findall(r"\]\(([^)]+)\)", path.read_text("utf-8")):
                target = target.split("#", 1)[0]
                if target and not target.startswith(("https://", "http://", "mailto:")):
                    self.assertTrue((path.parent / target).exists(), target)
        svg = ET.parse(ROOT / "docs/architecture.svg").getroot()
        self.assertEqual(svg.tag, "{http://www.w3.org/2000/svg}svg")
        self.assertTrue(svg.findtext("{http://www.w3.org/2000/svg}desc"))


if __name__ == "__main__":
    unittest.main()
