"""Check chat entry points and the corrected wake/recovery contracts."""

from pathlib import Path
import unittest

SKILLS = Path(__file__).resolve().parents[1] / "plugins/islo/skills"
LINES = SKILLS / "factory-lines"


class ChatContractTests(unittest.TestCase):
    def test_chat_entry_defers_authoring_and_local_installation(self):
        entry = (LINES / "SKILL.md").read_text()
        self.assertLess(len(entry.encode()), 6500)
        self.assertIn("references/own-agent.md", entry)
        self.assertNotIn("islo login", entry)
        self.assertNotIn("job-manifest.md", entry)

    def test_wake_runs_are_followed_and_polling_is_separate(self):
        waiting = (LINES / "references/wait-for-line-runs.md").read_text()
        self.assertNotIn("never woken", waiting)
        self.assertIn("three", waiting)
        self.assertIn("## Own agent / Line stage", waiting)

    def test_recovery_uses_outcome_and_confirms_stopped_state(self):
        recovery = (SKILLS / "line-manager-recovery/SKILL.md").read_text()
        self.assertNotIn("steer RUN_ID fail", recovery)
        self.assertIn('"outcome":"blocked"', recovery)
        self.assertIn("stopped", recovery)
        self.assertNotIn('"questions": [', recovery)

    def test_views_skill_preserves_authorization_and_revision_contract(self):
        views = (SKILLS / "views/SKILL.md").read_text()
        for rule in ("explicit_view_target", "chat_id", "request-id", "revision", "window.Islo.provider", "window.Islo.request", "approve"):
            with self.subTest(rule=rule):
                self.assertIn(rule, views)


if __name__ == "__main__":
    unittest.main()
