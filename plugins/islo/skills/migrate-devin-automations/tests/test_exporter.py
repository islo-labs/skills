"""Offline behavior tests: never use the network or a provider credential."""

import contextlib
from http.client import BadStatusLine
import importlib.util
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError, URLError

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests/fixtures"
SPEC = importlib.util.spec_from_file_location("exporter", ROOT / "scripts/dump_devin_automations.py")
exporter = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(exporter)


def fixture(name):
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


class ExporterTests(unittest.TestCase):
    def setUp(self):
        # Artificial sentinel, unrelated to any provider key.
        self.sentinel = "offline-" + "sensitive-sentinel"
        self.env = patch.dict(os.environ, {"DEVIN_API_KEY": self.sentinel, "DEVIN_ORG_ID": "org /עברית"}, clear=True)
        self.env.start()
        self.addCleanup(self.env.stop)
        # Fail closed if any test forgets to mock HTTP at the opener boundary.
        self.network = patch.object(exporter, "build_opener", side_effect=AssertionError("Network forbidden in offline tests"))
        self.network.start()
        self.addCleanup(self.network.stop)

    def run_cli(self, argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = exporter.main(argv)
        self.assertNotIn(self.sentinel, out.getvalue() + err.getvalue())
        return code, out.getvalue(), err.getvalue()

    def mock_http(self, payload=None, error=None):
        opener_patch = patch.object(exporter, "build_opener")
        mocked = opener_patch.start()
        self.addCleanup(opener_patch.stop)
        opener = mocked.return_value
        if error:
            opener.open.side_effect = error
        else:
            opener.open.return_value.__enter__.return_value.read.return_value = payload
        return opener

    def test_id_and_url_parsing(self):
        for value in (" x ", "auto-x", "https://app.devin.ai/automations/x/", "https://app.devin.ai/org/automations/auto-x?tab=history#run"):
            with self.subTest(value=value):
                self.assertEqual(exporter.parse_automation_id(value), "auto-x")
        self.assertEqual(exporter.parse_automation_id("https://app.devin.ai/automations/%D7%90"), "auto-א")

    def test_invalid_targets(self):
        for value in ("", "  ", "auto-", "bad/id", "x?foo", "ftp://app.devin.ai/automations/x", "https://app.devin.ai/other/x", "https://user:pass@app.devin.ai/automations/x", "https://app.devin.ai/automations/x%2Fy"):
            with self.subTest(value=value), self.assertRaises((exporter.ExportError, ValueError)):
                exporter.parse_automation_id(value)

    def test_base_url_security(self):
        for origin in ("http://remote.test", "https://user:pass@remote.test", "https://remote.test/path", "https://remote.test?key=x", "https://remote.test#fragment", "file:///etc/passwd"):
            with self.subTest(origin=origin), self.assertRaises(exporter.ExportError):
                exporter.validate_base_url(origin)
        self.assertEqual(exporter.validate_base_url("http://127.0.0.1:1234/"), "http://127.0.0.1:1234")

    def test_get_only_one_endpoint_encoding_and_timeout(self):
        opener = self.mock_http(b'{"automation_id":"auto-x"}')
        self.assertEqual(exporter.fetch_one("https://api.devin.ai", "org /א", "auto-x&y", self.sentinel)["automation_id"], "auto-x")
        request = opener.open.call_args.args[0]
        self.assertEqual(request.method, "GET")
        self.assertIsNone(request.data)
        self.assertEqual(request.full_url, "https://api.devin.ai/v3/organizations/org%20%2F%D7%90/automations/auto-x%26y")
        self.assertEqual(opener.open.call_args.kwargs["timeout"], 30)

    def test_pagination_fetches_last_page_then_sorts(self):
        pages = [fixture("page-1.json"), fixture("page-2.json")]
        with patch.object(exporter, "api_get", side_effect=pages) as get:
            result = exporter.fetch_all("https://api.devin.ai", "org /א", self.sentinel)
        self.assertEqual([x["automation_id"] for x in result], ["auto-a", "auto-ricco-fixture", "auto-z"])
        self.assertEqual(get.call_count, 2)
        self.assertEqual(get.call_args_list[0].args[1], "/v3/organizations/org%20%2F%D7%90/automations")
        self.assertEqual(get.call_args_list[0].args[3], {"first": 200})
        self.assertEqual(get.call_args_list[1].args[3], {"first": 200, "after": pages[0]["end_cursor"]})

    def test_query_components_are_encoded(self):
        opener = self.mock_http(b'{}')
        exporter.api_get("https://api.devin.ai", "/v3/organizations/org/automations", self.sentinel, {"first": 200, "after": "c/+? &=א"})
        self.assertEqual(opener.open.call_args.args[0].full_url, "https://api.devin.ai/v3/organizations/org/automations?first=200&after=c%2F%2B%3F%20%26%3D%D7%90")

    def test_empty_terminal_page(self):
        with patch.object(exporter, "api_get", return_value={"items": [], "has_next_page": False}):
            self.assertEqual(exporter.fetch_all("https://api.devin.ai", "org", self.sentinel), [])

    def test_empty_intermediate_page_does_not_end_export(self):
        pages = [{"items": [], "has_next_page": True, "end_cursor": "next"}, fixture("page-2.json")]
        with patch.object(exporter, "api_get", side_effect=pages) as get:
            self.assertEqual(len(exporter.fetch_all("https://api.devin.ai", "org", self.sentinel)), 2)
            self.assertEqual(get.call_count, 2)

    def test_malformed_pages_do_not_return_partial_exports(self):
        for page in ({}, [], {"items": {}, "has_next_page": False}, {"items": [], "has_next_page": "false"}, {"items": [], "has_next_page": True}, {"items": [], "has_next_page": True, "end_cursor": 4}, {"items": [None], "has_next_page": False}, {"items": [{"automation_id": 4}], "has_next_page": False}):
            with self.subTest(page=page), patch.object(exporter, "api_get", return_value=page), self.assertRaises(exporter.ExportError):
                exporter.fetch_all("https://api.devin.ai", "org", self.sentinel)

    def test_repeated_cursor_and_duplicate_ids_abort(self):
        for pages in (
            [{"items": [], "has_next_page": True, "end_cursor": "same"}] * 2,
            [{"items": [{"automation_id": "auto-x"}], "has_next_page": True, "end_cursor": "next"}, {"items": [{"automation_id": "auto-x"}], "has_next_page": False}],
        ):
            with patch.object(exporter, "api_get", side_effect=pages), self.assertRaises(exporter.ExportError):
                exporter.fetch_all("https://api.devin.ai", "org", self.sentinel)

    def test_invalid_json_and_wrong_root(self):
        for payload in (b'not JSON', b'\xff', b'[]', b'null', b'{"x": NaN}'):
            with self.subTest(payload=payload):
                self.mock_http(payload)
                with self.assertRaises(exporter.ExportError):
                    exporter.api_get("https://api.devin.ai", "/v3/organizations/org/automations", self.sentinel)

    def test_one_requires_automation_object(self):
        for item in ({}, [], {"automation_id": ""}, {"automation_id": None}):
            with patch.object(exporter, "api_get", return_value=item), self.assertRaises(exporter.ExportError):
                exporter.fetch_one("https://api.devin.ai", "org", "auto-x", self.sentinel)

    def test_http_errors_never_expose_body_reason_headers_or_url(self):
        for status in (301, 401, 403, 404, 429, 500):
            remote_error = HTTPError("https://remote.test/" + self.sentinel, status, "Authorization: Bearer " + self.sentinel, {"X-Private": self.sentinel}, io.BytesIO(self.sentinel.encode()))
            self.mock_http(error=remote_error)
            code, out, err = self.run_cli(["auto-x"])
            self.assertEqual(code, 1)
            self.assertEqual(out, "")
            self.assertIn(f"HTTP {status}", err)
            self.assertNotIn("Authorization", err)
            self.assertNotIn("remote.test", err)
            self.assertNotIn("Traceback", err)

    def test_network_and_timeout_errors_are_safe(self):
        for error in (URLError(self.sentinel), TimeoutError(self.sentinel), BadStatusLine(self.sentinel)):
            self.mock_http(error=error)
            code, _, err = self.run_cli(["auto-x"])
            self.assertEqual(code, 1)
            self.assertIn("network", err)

    def test_redirect_handler_refuses_followup(self):
        self.assertIsNone(exporter.NoRedirect().redirect_request(None, None, 302, "", {}, "https://other.test"))

    def test_cli_target_and_all_are_mutually_exclusive_and_required(self):
        for argv in ([], ["auto-x", "--all"], ["--unknown=" + self.sentinel]):
            with contextlib.redirect_stderr(io.StringIO()) as err, self.assertRaises(SystemExit) as result:
                exporter.main(argv)
            self.assertEqual(result.exception.code, 2)
            self.assertNotIn(self.sentinel, err.getvalue())

    def test_cli_one_url_and_org_override(self):
        with patch.object(exporter, "fetch_one", return_value=fixture("ricco.json")) as fetch:
            code, out, err = self.run_cli(["https://app.devin.ai/automations/ricco-fixture", "--org-id", "override", "--base-url", "https://trusted.example.test"])
        self.assertEqual((code, err), (0, ""))
        self.assertEqual(fetch.call_args.args[:3], ("https://trusted.example.test", "override", "auto-ricco-fixture"))
        self.assertEqual(json.loads(out)["automation_id"], "auto-ricco-fixture")

    def test_deterministic_utf8_output_file_and_stdout(self):
        pages = [fixture("page-1.json"), fixture("page-2.json")]
        with patch.object(exporter, "api_get", side_effect=pages):
            code, output, _ = self.run_cli(["--all"])
        data = json.loads(output)
        self.assertEqual(code, 0)
        self.assertEqual(output, json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2) + "\n")
        self.assertIn("סיכום", output)
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "export.json"
            # Different source key ordering must not change serialized bytes.
            reordered = [dict(reversed(list(item.items()))) for item in data]
            with patch.object(exporter, "fetch_all", return_value=reordered):
                code, out, err = self.run_cli(["--all", "-o", str(target)])
            self.assertEqual((code, out, err), (0, "", ""))
            self.assertEqual(target.read_bytes(), output.encode("utf-8"))

    def test_nested_secret_redaction_preserves_inspectable_fields(self):
        source = {"automation_id": "auto-x", "name": "Safe", "environment": {"DEVIN_API_KEY": self.sentinel, "OTHER_TOKEN": "private"}, "action": ["injected " + self.sentinel, "Authorization: Bearer unrelated-value"], "Authorization": "private", "unknown": {"field": 9}}
        with patch.object(exporter, "fetch_one", return_value=source):
            code, out, _ = self.run_cli(["auto-x"])
        self.assertEqual(code, 0)
        self.assertNotIn("private", out)
        self.assertNotIn("unrelated-value", out)
        result = json.loads(out)
        self.assertEqual(result["unknown"], {"field": 9})
        self.assertEqual(result["environment"]["DEVIN_API_KEY"], "[REDACTED]")

    def test_stdout_is_utf8_even_with_ascii_terminal_encoding(self):
        raw = io.BytesIO()
        stream = io.TextIOWrapper(raw, encoding="ascii")
        source = {"automation_id": "auto-x", "name": "סיכום"}
        with patch.object(exporter, "fetch_one", return_value=source), patch.object(exporter.sys, "stdout", stream), contextlib.redirect_stderr(io.StringIO()):
            code = exporter.main(["auto-x"])
        stream.flush()
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(raw.getvalue().decode("utf-8")), source)

    def test_missing_environment_and_write_errors_are_safe(self):
        with patch.dict(os.environ, {"DEVIN_API_KEY": ""}):
            code, _, err = self.run_cli(["auto-x"])
        self.assertEqual(code, 1)
        self.assertIn("required", err)
        with patch.object(exporter, "fetch_one", return_value=fixture("ricco.json")), patch.object(Path, "write_text", side_effect=OSError(self.sentinel)):
            code, _, err = self.run_cli(["auto-x", "-o", "/does-not-exist/export.json"])
        self.assertEqual(code, 1)
        self.assertIn("permissions", err)

    def test_authorization_headers_embedded_in_prompt_are_removed(self):
        source = {"automation_id": "auto-x", "prompt": "Do not copy Authorization: Basic opaque-value\nNext instruction"}
        with patch.object(exporter, "fetch_one", return_value=source):
            code, out, _ = self.run_cli(["auto-x"])
        self.assertEqual(code, 0)
        self.assertNotIn("opaque-value", out)
        self.assertNotIn("Authorization:", out)
        self.assertIn("Next instruction", out)

    def test_failed_export_leaves_existing_file_untouched(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "export.json"
            target.write_text("previous complete export\n")
            with patch.object(exporter, "fetch_all", side_effect=exporter.ExportError("Incomplete pagination")):
                code, out, _ = self.run_cli(["--all", "-o", str(target)])
            self.assertEqual((code, out), (1, ""))
            self.assertEqual(target.read_text(), "previous complete export\n")


if __name__ == "__main__":
    unittest.main()
