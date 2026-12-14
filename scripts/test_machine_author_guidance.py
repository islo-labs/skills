"""Guard automatic Machine builds, partial results, and resource defaults."""

from pathlib import Path
import unittest

MACHINES = (
    Path(__file__).resolve().parents[1]
    / "plugins/islo/skills/factory-lines/references/machines.md"
).read_text()


class MachineAuthorGuidanceTests(unittest.TestCase):
    def test_selects_modules_and_goals_without_questions(self):
        for rule in (
            "Include every CI module",
            "Leave docs-only modules out unless a selected module requires them",
            "continue immediately without a goals question",
            "Ask only when nothing at all can be built",
            "Read CI workflows and repository docs once",
        ):
            with self.subTest(rule=rule):
                self.assertIn(rule, MACHINES)
        self.assertNotIn("ask that choice, then stop", MACHINES)
        self.assertNotIn("Ask once whether those goals are good enough", MACHINES)

    def test_reports_partial_results_and_preserves_secret_boundary(self):
        for rule in (
            "Use CI placeholders or test fixtures",
            "leave out only the affected component",
            "Return `blocked` only when nothing can be built",
            "Do not try to attach credentials, gateway profiles, or environments from the sandbox",
            "never values",
            "exit 137",
            "keep the module and report the failing test",
            "retry only that failing test entrypoint once",
            "Do not run full test suites before Finalize at verify level",
        ):
            with self.subTest(rule=rule):
                self.assertIn(rule, MACHINES)
        self.assertNotIn("stop work immediately", MACHINES)
        self.assertNotIn("all selected suites pass", MACHINES)

    def test_chooses_sufficient_capacity_and_nightly_refresh(self):
        self.assertIn("--vcpus 4 --memory-mb 8192", MACHINES)
        self.assertIn("frontend production build or more than three repositories", MACHINES)
        self.assertIn("0 2 * * *", MACHINES)
        self.assertIn("nightly refresh by default", MACHINES)


if __name__ == "__main__":
    unittest.main()
