"""Keep documented card links and the app card registry in sync."""

import unittest

import validate_chat_links as validator


class ChatLinkTests(unittest.TestCase):
    def test_supported_links_and_badges(self):
        for url in (
            '/sandboxes/worker?view=card&region=eu',
            '/factories/acme/agents/triage?view=card',
            '/factories/agent/chat/chat-id?view=card',
            '/integrations?view=mcp&connect=linear',
            '/settings/integrations?view=connect&connect=github',
            '/integrations?view=mcp&url=https%3A%2F%2Fmcp.executor.sh%2Fmcp&name=Executor',
            '/factories/acme/runs/lines?view=table',
            '/factories/acme/runs/lines?view=inbox',
            '/factories/acme/runs?view=table',
            '/factories/acme/runs?view=inbox',
            '/factories/acme/runs/lines/run-id?view=inbox',
            '/factories/acme/runs/lines/run-id?view=card',
            '/factories/acme/machines/worker?view=card',
            '/factories/acme/machines?view=repos',
            '/factories/acme/recipes?view=cards',
            '/integrations?view=tools',
            '/factories/acme/jobs/daily?view=card',
            '/factories/acme/lines/triage?view=card',
            '/factories/acme/lines?view=table',
            '/factories/acme/knowledge/guide?view=card',
            '/settings/environments/dev?view=card',
            '/settings/gateway/ID?view=card',
            '/settings/gateway/ID?view=card&host=registry.npmjs.org',
            '/integrations?view=connect&connect=linear',
            '/settings/integrations?view=mcp&connect=linear',
            '/factories/acme/runs/lines/run-id?view=question',
            'https://app.islo.dev/factories/acme/knowledge?view=table',
            '/anything?view=chip',
            '/anything',
            'https://example.com/anything?view=cards',
            '../../islo-chat-cards/references/resources.md#supported-views',
        ):
            with self.subTest(url=url):
                self.assertEqual(validator.violations(f'[Object]({url})'), [])

    def test_rejects_unknown_views_and_paths(self):
        for url in (
            '/sandboxes/worker?view=cards',
            '/settings/gateway/ID?view=table',
            '/factories/acme/agents/triage/extra?view=card',
            '/factories/acme/machines?view=card',
            '/factories/acme/machines/worker?view=repos',
            '/factories/acme/recipes?view=card',
            '/factories/acme/recipes/review?view=cards',
            'https://app.islo.dev/factories/acme/lines?view=card',
        ):
            with self.subTest(url=url):
                self.assertEqual(validator.violations(f'`{url}`'), [url])

    def test_requires_integration_selector(self):
        for url in (
            '/integrations?view=connect',
            '/integrations?view=connect&url=https%3A%2F%2Fexample.com',
            '/integrations?view=mcp',
            '/settings/integrations?view=mcp&connect=',
        ):
            with self.subTest(url=url):
                self.assertEqual(validator.violations(url), [url])

    def test_legacy_factory_links_still_fail(self):
        for url in (
            '/factory/acme/runs/lines/id?view=card',
            '/factory/acme/lines/name',
            '/factories/FACTORY_ID/lines/name?view=chip',
        ):
            with self.subTest(url=url):
                self.assertEqual(validator.violations(url), [url])

    def test_table_covers_registry(self):
        self.assertEqual(validator.coverage_violations(validator.REFERENCE.read_text()), [])

    def test_missing_table_row_fails_even_with_example_elsewhere(self):
        text = validator.REFERENCE.read_text()
        rows = text.splitlines()
        for row in rows:
            if row.startswith('|') and '?view=mcp' in row:
                rows_without_mcp = '\n'.join(line for line in rows if line != row)
                self.assertEqual(
                    validator.coverage_violations(rows_without_mcp), ['MCP server']
                )
                break
        else:
            self.fail('MCP server needs a Supported views row')

    def test_table_coverage_is_limited_to_supported_views(self):
        self.assertTrue(validator.coverage_violations(
            '## Examples\n| Agent | `/factories/acme/agents/triage?view=card` | Example |\n'
        ))


if __name__ == '__main__':
    unittest.main()
