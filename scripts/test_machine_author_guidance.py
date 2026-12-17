"""Keep the Machine Author workflow in its product prompt, not in the shared skill."""

from pathlib import Path
import unittest


MACHINES = (
    Path(__file__).resolve().parents[1]
    / "plugins/islo/skills/islo-machines/references/machines.md"
).read_text()


class MachineAuthorGuidanceTests(unittest.TestCase):
    def test_skill_does_not_copy_the_author_workflow(self):
        for author_only in (
            "## How to discover components",
            "## How to discover configuration",
            "## Questions Author may ask",
            "## What Author writes",
            "author_state",
        ):
            with self.subTest(author_only=author_only):
                self.assertNotIn(author_only, MACHINES)


if __name__ == "__main__":
    unittest.main()
