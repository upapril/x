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
)


class ArchiveValidationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = validate(ROOT)

    def test_archive_valid(self):
        self.assertTrue(self.report["ok"], "\n".join(self.report["errors"]))

    def test_counts(self):
        summary = self.report["summary"]
        self.assertEqual(summary["total_posts"], 70177)
        self.assertEqual(summary["handles"]["alexandr_wang"]["posts"], 3775)
        self.assertEqual(summary["handles"]["iiiinvest"]["posts"], 4915)
        self.assertEqual(summary["handles"]["silverfang88"]["posts"], 19946)
        self.assertEqual(summary["handles"]["taresky"]["posts"], 33336)
        self.assertEqual(summary["handles"]["thankUcrypto"]["posts"], 8205)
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
        self.assertIn("19,946", readme)
        self.assertIn("3,775", readme)
        self.assertIn("4,915", readme)
        self.assertIn("33,336", readme)
        self.assertIn("8,205", readme)
        self.assertIn("70,177", readme)
        self.assertIn("partial", lowered)
        self.assertIn("INSIGHTS.md", readme)
        self.assertIn("FINANCE_SKILLS_COMPARISON.md", readme)
        self.assertIn("remaining", lowered)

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
