#!/usr/bin/env python3
"""Read-only Devin v3 automation export. Uses only the Python standard library."""

import argparse
from http.client import HTTPException
import json
import os
import re
import sys
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote, unquote, urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

TIMEOUT_SECONDS = 30


class ExportError(Exception):
    """A safe, actionable export failure (never an upstream response body)."""


def redact(value, api_key):
    """Keep field paths while removing known credentials and secret-valued fields."""
    if isinstance(value, dict):
        result = {}
        for key, item in value.items():
            secret = re.search(
                r"authorization|api[_-]?key|token|password|secret|credential",
                key, re.IGNORECASE,
            )
            result[redact(key, api_key)] = "[REDACTED]" if secret else redact(item, api_key)
        return result
    if isinstance(value, list):
        return [redact(item, api_key) for item in value]
    if isinstance(value, str):
        if api_key:
            value = value.replace(api_key, "[REDACTED]")
        value = re.sub(r"\bauthorization\s*[:=][^\r\n]*", "[REDACTED]", value, flags=re.IGNORECASE)
        return re.sub(r"\bBearer\s+[^\s\"'<>]+", "[REDACTED]", value, flags=re.IGNORECASE)
    return value


def parse_automation_id(value: str) -> str:
    value = value.strip().rstrip("/")
    if "://" in value:
        parsed = urlsplit(value)
        if parsed.scheme not in {"http", "https"} or not parsed.hostname or parsed.username or parsed.password:
            raise ExportError("Target must be an automation ID or an HTTP(S) automation URL.")
        match = re.fullmatch(r".*/automations/([^/]+)", parsed.path.rstrip("/"))
        if not match:
            raise ExportError("Automation URL must end in /automations/ID.")
        value = unquote(match.group(1))
    if not value or value == "auto-" or re.search(r"[\s/?#]", value):
        raise ExportError("Automation ID must be nonempty and contain no whitespace, slash, query or fragment.")
    return value if value.startswith("auto-") else f"auto-{value}"


def validate_base_url(base_url):
    parsed = urlsplit(base_url)
    local_http = parsed.scheme == "http" and parsed.hostname in {"localhost", "127.0.0.1", "::1"}
    if (
        (parsed.scheme != "https" and not local_http)
        or not parsed.hostname or parsed.username or parsed.password
        or parsed.query or parsed.fragment or parsed.path not in {"", "/"}
    ):
        raise ExportError("Base URL must be an HTTPS origin (HTTP allowed only on loopback), without credentials, path, query or fragment.")
    return base_url.rstrip("/")


class NoRedirect(HTTPRedirectHandler):
    # Never forward a gateway credential to a redirect destination.
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def reject_constant(value):
    raise ValueError("Nonstandard JSON constant")


def api_get(base_url, path, api_key, params=None):
    url = validate_base_url(base_url) + path
    if params:
        url += "?" + urlencode(params, quote_via=quote, safe="")
    request = Request(url, headers={"Authorization": f"Bearer {api_key}", "Accept": "application/json"}, method="GET")
    try:
        with build_opener(NoRedirect()).open(request, timeout=TIMEOUT_SECONDS) as response:
            payload = response.read()
    except HTTPError as exc:
        exc.close()
        hint = {
            401: "Check the Devin connection and organization access.",
            403: "Check organization permissions.",
            404: "Check the organization and automation ID.",
            429: "Rate limited; retry later.",
        }.get(exc.code, "Redirect refused; verify the trusted base URL." if 300 <= exc.code < 400 else "Check Devin availability and retry deliberately.")
        raise ExportError(f"Devin GET failed (HTTP {exc.code}). {hint}") from None
    except (URLError, HTTPException, OSError, ValueError):
        raise ExportError("Devin GET failed: connection, TLS or timeout error; check the base URL and network.") from None
    try:
        data = json.loads(payload.decode("utf-8"), parse_constant=reject_constant)
    except (ValueError, UnicodeError):
        raise ExportError("Devin GET returned invalid UTF-8 JSON.") from None
    if not isinstance(data, dict):
        raise ExportError("Devin GET must return a JSON object.")
    return data


def validate_automation(item):
    if not isinstance(item, dict) or not isinstance(item.get("automation_id"), str) or not item["automation_id"].strip():
        raise ExportError("Malformed automation: expected an object with a nonempty automation_id string.")
    return item


def fetch_one(base_url, org_id, automation_id, api_key):
    path = f"/v3/organizations/{quote(org_id, safe='')}/automations/{quote(automation_id, safe='')}"
    return validate_automation(api_get(base_url, path, api_key))


def fetch_all(base_url, org_id, api_key):
    path = f"/v3/organizations/{quote(org_id, safe='')}/automations"
    items, after, seen_cursors, seen_ids = [], None, set(), set()
    while True:
        params = {"first": 200}
        if after is not None:
            params["after"] = after
        page = api_get(base_url, path, api_key, params)
        if not isinstance(page, dict) or not isinstance(page.get("items"), list) or type(page.get("has_next_page")) is not bool:
            raise ExportError("Malformed automation page: items array and has_next_page boolean required.")
        for item in page["items"]:
            validate_automation(item)
            if item["automation_id"] in seen_ids:
                raise ExportError("Duplicate automation_id across pages; export aborted. Retry from the beginning.")
            seen_ids.add(item["automation_id"])
            items.append(item)
        if not page["has_next_page"]:
            break
        after = page.get("end_cursor")
        if not isinstance(after, str) or not after or after in seen_cursors:
            raise ExportError("Incomplete pagination: missing or repeated end_cursor; export aborted.")
        seen_cursors.add(after)
    return sorted(items, key=lambda item: item["automation_id"])


class SafeParser(argparse.ArgumentParser):
    def error(self, message):
        super().error(redact(message, os.environ.get("DEVIN_API_KEY", "")))


def main(argv=None):
    parser = SafeParser(description=__doc__)
    selection = parser.add_mutually_exclusive_group(required=True)
    selection.add_argument("target", nargs="?", help="Automation ID or app URL; the URL is parsed, never requested")
    selection.add_argument("--all", action="store_true", help="Export every automation, following all pages")
    parser.add_argument("--org-id", default=os.environ.get("DEVIN_ORG_ID"), help="Organization ID (default: DEVIN_ORG_ID)")
    parser.add_argument("--base-url", default="https://api.devin.ai", help="Trusted API origin; receives the gateway credential")
    parser.add_argument("-o", "--output", type=Path, help="Write UTF-8 JSON to this file (default: stdout)")
    args = parser.parse_args(argv)
    api_key = os.environ.get("DEVIN_API_KEY", "")
    try:
        if not api_key or not args.org_id or not args.org_id.strip():
            raise ExportError("DEVIN_API_KEY and an organization ID (--org-id or DEVIN_ORG_ID) are required; check islo status -o json.")
        base_url = validate_base_url(args.base_url)
        data = fetch_all(base_url, args.org_id, api_key) if args.all else fetch_one(base_url, args.org_id, parse_automation_id(args.target), api_key)
        output = json.dumps(redact(data, api_key), ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + "\n"
        if args.output:
            args.output.write_text(output, encoding="utf-8")
        elif hasattr(sys.stdout, "buffer"):
            sys.stdout.buffer.write(output.encode("utf-8"))
        else:
            sys.stdout.write(output)
    except (ExportError, ValueError) as exc:
        print(f"Export failed: {redact(str(exc), api_key)}", file=sys.stderr)
        return 1
    except OSError:
        print("Export failed: unable to read the response or write output; check file permissions and disk space.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
