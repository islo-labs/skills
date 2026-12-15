"""Guard the mid-turn failure exception to the MCP card repetition rule."""

from pathlib import Path
import unittest

REFERENCE = Path(__file__).resolve().parents[1] / 'plugins/islo/skills/factory-lines/references/chat-embeds.md'


class McpFailureGuidanceTests(unittest.TestCase):
    def test_terminal_failure_guidance(self):
        section = REFERENCE.read_text().split('## MCP setup cards\n', 1)[1].split('\n## ', 1)[0]
        for required in (
            'blocked by gateway policy',
            'requires credential injection',
            '401/403',
            'reason=auth',
            'one sentence',
            'once per server per turn',
            'OAuth challenge',
        ):
            with self.subTest(required=required):
                self.assertIn(required, section)
        self.assertNotIn('If the MCP fails later, refer to the earlier card', section)


if __name__ == '__main__':
    unittest.main()
