"""Local checks for the expanded X archive. No network."""
from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "_tools"))

from validate_archive import HANDLES, validate  # noqa: E402

PRIOR_THREE = (
    "7c43efc9646ebe174a1e5d43c669865d982909ba",
    "5e939e92cad74c649388927b7d19770641b03240",
)
PRIOR_FIVE = (
    "664f9ba26af026d0f917c6e55579f498790792ce",
    "e21cbe0c18d98b2d2fe460a838ed643833e086ef",
    "142cf008a5ad509f38b0a18e734cd90cec2d5a4a",
    "8d416747a13006041498f30b2ae3b6e5dfecd8d3",
    "ccd861eeacc0046fb199205a246fbbb8c25ca374",
    "8f2080559599189171a3e6a4a62c91ac694edeef",
    "28771d83b59acf975565f88ffd36b45c403c8e3d",
    "aa29670049be7d6c9a26f2c9351c19511d6b453f",
    "c7cc86fc74dad01e7a74baaacd77d49f10225c99",
    "5e779d16105a70d7ace30a9345524ddbc83b9424",
    "03c717775e375494f23c08e1360149213615056b",
    "71cdf62c45f0fe212f7fc2978ef04173d6bb3c5d",
    "232f05b4d9d39a6745cc9c07389bbd9a42d7f090",
    "943b60259bdea417b588d9b2217448bac09bae48",
    "db436cbf82dc9c980b9e56ee94effb9bdb556c8c",
    "1d7ee2ceb4fd35e701834ef3bed0cc3e6f101873",
    "cf2cdc3d6f21e51dad62ba51fc0de3903d4d71aa",
    "3029727e4c17c1f0055bf1fbf0a6b15aea003a83",
    "ae52f7704e686748461fa8c47dd689ead945a231",
    "bf46f2683bfa0a587dd3b1c787c4d4ccfd1cb163",
)


class ArchiveValidationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = validate(ROOT)

    def test_archive_valid(self):
        self.assertTrue(self.report["ok"], "\n".join(self.report["errors"]))

    def test_counts(self):
        summary = self.report["summary"]
        self.assertEqual(summary["total_posts"], 70618)
        self.assertEqual(summary["handles"]["alexandr_wang"]["posts"], 3925)
        self.assertEqual(summary["handles"]["iiiinvest"]["posts"], 4940)
        self.assertEqual(summary["handles"]["silverfang88"]["posts"], 20030)
        self.assertEqual(summary["handles"]["taresky"]["posts"], 33458)
        self.assertEqual(summary["handles"]["thankUcrypto"]["posts"], 8265)
        self.assertLess(
            summary["handles"]["taresky"]["posts"],
            summary["handles"]["taresky"]["profile_post_count"],
        )
        self.assertEqual(summary["handles"]["alexandr_wang"]["profile_post_count"], 3762)
        self.assertEqual(summary["handles"]["iiiinvest"]["profile_post_count"], 4858)
        self.assertEqual(summary["handles"]["silverfang88"]["profile_post_count"], 19982)
        self.assertFalse(summary["completeness_claim"])
        self.assertFalse(summary["pagination_verified_complete"])

    def test_string_ids_and_order_are_in_the_validator(self):
        # The shared validator is the check. This asserts it actually ran all handles.
        self.assertEqual(set(self.report["summary"]["handles"]), set(HANDLES))

    def test_manifests_deny_completeness(self):
        manifests = []
        for handle in HANDLES:
            manifest = json.loads((ROOT / handle / "coverage_manifest.json").read_text(encoding="utf-8"))
            self.assertIs(manifest["claim_all_tweets"], False)
            manifests.append(manifest)
        stored = sum(m["unique_posts_stored"] for m in manifests)
        reported = sum(m["profile_post_count_at_first_lookup"] for m in manifests)
        self.assertLess(stored, reported)

    def test_known_bad_citation_is_not_linked(self):
        text = (ROOT / "alexandr_wang" / "analysis.md").read_text(encoding="utf-8")
        self.assertNotIn("status/809675263590961152", text)
        self.assertTrue("absent" in text or "must not be reused" in text or "not a source" in text)
        self.assertIn("809663723006611456", text)

    def test_readme_states_partial_archive(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        lowered = readme.lower()
        self.assertIn("partial", lowered)
        self.assertIn("20,030", readme)
        self.assertIn("3,925", readme)
        self.assertIn("4,940", readme)
        self.assertIn("33,458", readme)
        self.assertIn("8,265", readme)
        self.assertIn("70,618", readme)
        self.assertIn("70,581", readme)
        self.assertIn("partial", lowered)
        self.assertIn("INSIGHTS.md", readme)
        self.assertIn("FINANCE_SKILLS_COMPARISON.md", readme)
        self.assertIn("remaining", lowered)

    def test_day9_packaged_ids_remain(self):
        day8 = set()
        for handle in HANDLES:
            old = subprocess.check_output(
                ["git", "show", f"aa29670049be7d6c9a26f2c9351c19511d6b453f:{handle}/normalized/posts.jsonl"],
                cwd=ROOT,
            ).decode("utf-8")
            day8.update(json.loads(line)["id"] for line in old.splitlines() if line.strip())
        day9_pages = set()
        for handle in HANDLES:
            for path in (ROOT / handle / "raw").glob("page_*.json"):
                doc = json.loads(path.read_text(encoding="utf-8"))
                label = str((doc.get("request") or {}).get("window_label") or "")
                if not label.startswith("day9-inc"):
                    continue
                for item in doc.get("data") or []:
                    if isinstance(item, dict) and item.get("id"):
                        day9_pages.add(str(item["id"]))
        day9 = day8 | day9_pages
        self.assertEqual(len(day8), 70177)
        self.assertEqual(len(day9_pages - day8), 56)
        self.assertEqual(len(day9), 70233)
        current = set()
        added = {"day9": 0, "day10": 0}
        for handle in HANDLES:
            manifest = json.loads((ROOT / handle / "coverage_manifest.json").read_text(encoding="utf-8"))
            added["day9"] += manifest["day9_added_vs_day8"]
            added["day10"] += manifest["day10_added_vs_day9"]
            for line in (ROOT / handle / "normalized" / "posts.jsonl").read_text(encoding="utf-8").splitlines():
                if line.strip():
                    current.add(json.loads(line)["id"])
        self.assertEqual(added["day9"], 56)
        self.assertEqual(added["day10"], 15)
        self.assertFalse(day9 - current, f"dropped {len(day9 - current)} day-9 ids")

    def test_expanded_store_keeps_first_pass_ids(self):
        plan = [(commit, ("alexandr_wang", "iiiinvest", "silverfang88")) for commit in PRIOR_THREE]
        for commit in PRIOR_FIVE:
            plan.append((commit, HANDLES))
        for commit, handles in plan:
            for handle in handles:
                old = subprocess.check_output(
                    ["git", "show", f"{commit}:{handle}/normalized/posts.jsonl"],
                    cwd=ROOT,
                ).decode("utf-8")
                old_ids = {json.loads(line)["id"] for line in old.splitlines() if line.strip()}
                new_ids = set()
                for line in (ROOT / handle / "normalized" / "posts.jsonl").read_text(encoding="utf-8").splitlines():
                    if line.strip():
                        new_ids.add(json.loads(line)["id"])
                missing = old_ids - new_ids
                self.assertFalse(missing, f"{handle} at {commit[:7]} dropped {len(missing)} ids")


if __name__ == "__main__":
    unittest.main()
