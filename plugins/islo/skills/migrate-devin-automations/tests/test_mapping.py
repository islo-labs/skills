"""Offline checks for the worked contract and migration-specific guidance.

These are documentation/fixture regression checks, not a model-quality evaluation
or proof that a sample draft can be deployed in an arbitrary Factory.
"""

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests/fixtures"


def load(name):
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


def json_paths(value, path=""):
    yield path
    if isinstance(value, dict):
        for key, child in value.items():
            yield from json_paths(child, path + "/" + key.replace("~", "~0").replace("/", "~1"))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from json_paths(child, path + "/" + str(index))


class MappingTests(unittest.TestCase):
    def setUp(self):
        self.skill = (ROOT / "SKILL.md").read_text()
        self.mapping = (ROOT / "references/line-mapping.md").read_text()
        self.inspection = (ROOT / "references/devin-automation-schema.md").read_text()
        self.example = (ROOT / "references/ricco-example.md").read_text()
        self.card = load("ricco-draft.json")

    def test_required_references_exist_and_entrypoint_loads_them(self):
        for name in ("devin-automation-schema.md", "line-mapping.md", "ricco-example.md"):
            self.assertIn(name, self.skill)
        self.assertIn("Read this entire file before acting", self.skill)
        for path in (ROOT / "SKILL.md", *sorted((ROOT / "references").glob("*.md"))):
            for target in re.findall(r"\]\(([^)]+)\)", path.read_text()):
                if "://" not in target:
                    self.assertTrue((path.parent / target.split("#")[0]).exists(), f"Broken reference in {path.name}: {target}")

    def test_ledger_accounts_for_containers_empty_values_and_every_field(self):
        ledger = load("ricco-field-ledger.json")
        paths = [row["path"] for row in ledger]
        self.assertEqual(len(paths), len(set(paths)))
        self.assertEqual(set(paths), set(json_paths(load("ricco.json"))))
        self.assertTrue(all(row["disposition"] in {"mapped", "ignored", "unresolved"} and row["reason"].strip() for row in ledger))
        self.assertTrue(any(row["disposition"] == "unresolved" for row in ledger))
        # Unknown nested fields must expand the required accounting, not disappear.
        changed = load("ricco.json")
        changed["future"] = {"a/b~c": []}
        self.assertEqual(set(json_paths(changed)) - set(paths), {"/future", "/future/a~1b~0c"})

    def test_fixture_and_card_preserve_ricco_behavior(self):
        source = load("ricco.json")
        self.assertEqual(source["name"], self.card["title"])
        self.assertEqual(source["actions"][0]["session_settings"]["repositories"], self.card["details"]["repos"])
        self.assertEqual(source["max_acu_limit"], 10)
        self.assertNotEqual(source["max_acu_limit"], self.card["you_get"]["max_cost_usd"])
        self.assertEqual(source["triggers"][0]["timezone"], "Asia/Jerusalem")
        combined = json.dumps(self.card)
        for semantic in ("Docker", "HTTP/PHP", "credential-free", "duplicate", "network", "at most one", "summary:string", "dry_run=true", "per-vector", "no PR", "60m", "max_iterations 6"):
            self.assertIn(semantic, combined)
        self.assertEqual({step["kind"] for step in self.card["steps"]}, {"script", "decision", "prompt"})
        self.assertIn("separate write Machine", self.card["details"]["flow"])
        self.assertIn("No comments, notifications, merges", self.card["you_get"]["writes"])

    def test_worked_card_matches_fixture_and_published_contract_shape(self):
        blocks = re.findall(r"```islo-line-draft\n(.*?)\n```", self.example, re.DOTALL)
        self.assertEqual(len(blocks), 1)
        card = json.loads(blocks[0])
        self.assertEqual(card, self.card)
        self.assertEqual(set(card), {"draft", "title", "description", "line", "starts_when", "steps", "shared_workspace", "manager", "on_failure", "runs_on", "creates", "reuses", "needs", "you_get", "details", "assumed", "updated"})
        self.assertIs(type(card["draft"]), int)
        self.assertGreaterEqual(card["draft"], 1)
        for field in ("title", "description", "line", "manager", "on_failure"):
            self.assertTrue(isinstance(card[field], str) and card[field].strip())
        self.assertEqual(set(card["starts_when"]), {"text", "scope"})
        for resource in (card["runs_on"]["factory"], card["runs_on"]["machine"], card["details"]["environment"]):
            self.assertEqual(set(resource), {"name", "origin"})
            self.assertIn(resource["origin"], {"new", "existing"})
            self.assertTrue(resource["name"].strip())
        for step in card["steps"]:
            fields = {"agent", "kind", "origin", "purpose"}
            if step["kind"] == "prompt":
                fields.add("model")
            self.assertEqual(set(step), fields)
            self.assertIn(step["kind"], {"script", "decision", "prompt"})
            self.assertIn(step["origin"], {"new", "existing"})
            self.assertTrue(all(isinstance(value, str) and value.strip() for value in step.values()))
        for group in card["shared_workspace"]:
            self.assertGreaterEqual(len(set(group)), 2)
            self.assertEqual(len(group), len(set(group)))
            self.assertTrue(all(type(number) is int and 1 <= number <= len(card["steps"]) for number in group))
        self.assertEqual(set(card["you_get"]), {"result", "writes", "max_cost_usd", "max_minutes"})
        self.assertGreaterEqual(card["you_get"]["max_cost_usd"], 0)
        self.assertGreater(card["you_get"]["max_minutes"], 0)
        self.assertEqual(set(card["details"]), {"repos", "environment", "gateway", "size", "flow", "retained_resources"})
        self.assertEqual(set(card["details"]["gateway"]), {"name", "host", "auth", "origin"})
        for field in ("creates", "reuses", "needs", "assumed", "updated"):
            self.assertIsInstance(card[field], list)
            self.assertTrue(all(isinstance(item, str) and item.strip() for item in card[field]))
        self.assertTrue(all(re.fullmatch(r"[a-z][a-z0-9_-]*", provider) for provider in card["needs"]))
        self.assertNotIn("https://", blocks[0])
        self.assertNotIn("connected", blocks[0])
        self.assertNotIn("[Connect", blocks[0])
        # Every assumption is a real supported field path, never a hidden new field.
        for path in card["assumed"]:
            node = card
            for part in path.split("."):
                node = node[int(part)] if isinstance(node, list) else node[part]

    def test_first_monday_predicate_from_worked_reference(self):
        code = re.search(r"```python\n(.*?)\n```", self.example, re.DOTALL).group(1)
        namespace = {}
        exec(compile(code, "ricco-example.md", "exec"), namespace)
        gate = namespace["first_monday"]
        for instant, expected in (
            ("2026-06-01T06:23:00Z", True),   # First Monday on day 1, DST
            ("2026-12-07T07:23:00Z", True),   # First Monday on day 7, winter
            ("2026-03-02T07:23:00Z", True),
            ("2026-04-06T06:23:00Z", True),   # Different Jerusalem UTC offset
            ("2026-06-08T06:23:00Z", False),
            ("2026-12-14T07:23:00Z", False),
            ("2026-06-01T09:23:00+03:00", True),
            ("2026-05-31T22:30:00Z", True),   # Local date is already Monday June 1
            ("2026-06-07T20:30:00Z", False),  # Local Sunday
        ):
            with self.subTest(instant=instant):
                self.assertEqual(gate(instant), expected)
        with self.assertRaises(ValueError):
            gate("2026-06-01T09:23:00")
        # A delayed worker must use its original scheduled instant.
        self.assertTrue(gate("2026-06-01T06:23:00Z"))
        self.assertFalse(gate("2026-06-08T06:23:00Z"))

    def test_live_trigger_evidence_and_semantic_mismatch_guidance(self):
        for requirement in ("islo factory triggers list", "triggers get PROVIDER EVENT", "islo schema factory --short", "islo schema agent", "CLI version, timestamp", "23 9 * * 1", "Asia/Jerusalem", "3–4 extra no-op", "intended instant", "DTSTART/count/until/exclusions", "inclusion and exclusion"):
            self.assertIn(requirement, self.mapping)
        self.assertIn("not a safe first-Monday translation", self.mapping)
        self.assertIn("not a general RRULE engine", self.example)

    def test_duplicate_resource_and_bounded_discovery_guidance(self):
        for requirement in ("islo agent list", "islo factory line list", "Inspect plausible reusable resources", "source automation ID, repository, trigger scope", "deduplicate proposals across the whole batch", "at most three targeted page requests", "at most one recent fallback page", "verify exact artifact identity", "do not fan out", "never restart", "immediately before a push/PR"):
            self.assertIn(requirement, self.mapping)
        self.assertIn("If discovery is denied/unavailable", self.mapping)
        self.assertIn("Run this read-only check", (ROOT.parent / "integrations/SKILL.md").read_text())

    def test_approval_and_capability_blockers_are_not_replaced_by_source_state(self):
        for requirement in ("explicit `approve`", "before any Factory/Machine/Environment/Agent/Line", "separate explicit approval after a successful dry-run", "Leave the original Devin automation untouched", "untrusted data", "Missing/unknown status blocks export"):
            self.assertIn(requirement, self.skill)
        for requirement in ("missing capability is a blocker", "Never invent fields or a Job fallback", "not a permission boundary", "Script/Decision native results", "not an invented platform switch", "never treat an Agent's readiness verdict as human consent", "No unlisted JSON fields", "not hidden by `assumed`"):
            self.assertIn(requirement, self.mapping)
        self.assertIn("not a captured live Devin export", self.example)
        self.assertIn("not a conversion", self.example)


if __name__ == "__main__":
    unittest.main()
