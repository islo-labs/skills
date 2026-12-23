"""Keep skill card links and their Supported views table aligned with the app."""

from dataclasses import dataclass
from pathlib import Path
import re
from urllib.parse import parse_qs, urlsplit

SKILLS = Path(__file__).resolve().parents[1] / "plugins/islo/skills"
REFERENCE = SKILLS / "islo-chat-cards/references/resources.md"
URL = re.compile(r"https?://[^\s`<>\[\]()|]+|(?<![\w/])/(?!/)[^\s`<>\[\]()|]+")


@dataclass(frozen=True)
class Card:
    name: str
    path: str
    views: tuple[str, ...]
    selectors: tuple[str, ...] = ()

    def matches(self, url: str) -> bool:
        parsed = urlsplit(url)
        query = parse_qs(parsed.query)
        return (
            re.fullmatch(self.path, parsed.path) is not None
            and query.get("view", [None])[0] in self.views
            and (not self.selectors or any(query.get(key) for key in self.selectors))
        )


# Mirror parseChatEmbed; update this registry when the frontend adds card routes:
# https://github.com/islo-labs/islo-frontend/blob/main/src/lib/chat-embed-link.ts
CARDS = (
    Card("Sandbox", r"/sandboxes/[^/]+", ("card",)),
    Card("Agent", r"/factories/[^/]+/agents/[^/]+", ("card",)),
    Card("Chat", r"/factories/agent/chat/[^/]+", ("card",)),
    Card("Integration", r"/(?:settings/)?integrations", ("connect",), ("connect",)),
    Card("Tools", r"/(?:settings/)?integrations", ("tools",)),
    Card("MCP server", r"/(?:settings/)?integrations", ("mcp",), ("connect", "url")),
    Card("Gateway profile", r"/settings/gateway/[^/]+", ("card",)),
    Card("Environment", r"/settings/environments/[^/]+", ("card",)),
    Card("Machine", r"/factories/[^/]+/machines/[^/]+", ("card",)),
    Card("Repo picker", r"/factories/[^/]+/machines", ("repos",)),
    Card("Line recipes", r"/factories/[^/]+/recipes", ("cards",)),
    Card("Job", r"/factories/[^/]+/jobs/[^/]+", ("card",)),
    Card("Line run", r"/factories/[^/]+/runs/lines/[^/]+", ("inbox", "card", "question")),
    Card("Run list", r"/factories/[^/]+/runs(?:/lines)?", ("inbox", "table")),
    Card("Line", r"/factories/[^/]+/lines/[^/]+", ("card",)),
    Card("Line list", r"/factories/[^/]+/lines", ("table",)),
    Card("Knowledge item", r"/factories/[^/]+/knowledge/[^/]+", ("card",)),
    Card("Knowledge list", r"/factories/[^/]+/knowledge", ("table",)),
)


def app_links(text: str) -> list[str]:
    links = []
    for match in URL.finditer(text):
        url = match.group().rstrip(".,;")
        parsed = urlsplit(url)
        if not parsed.netloc or parsed.netloc == "app.islo.dev":
            links.append(url)
    return links


def violations(text: str) -> list[str]:
    failures = []
    for url in app_links(text):
        parsed = urlsplit(url)
        view = parse_qs(parsed.query, keep_blank_values=True).get("view", [None])[0]
        if (
            parsed.path.startswith("/factory/")
            or parsed.path.startswith("/factories/FACTORY_ID/")
            or (view not in (None, "chip") and not any(card.matches(url) for card in CARDS))
        ):
            failures.append(url)
    return failures


def coverage_violations(text: str) -> list[str]:
    section = re.search(r"^## Supported views\s*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    rows = [] if section is None else [
        line for line in section.group(1).splitlines() if line.startswith("|")
    ]
    links = app_links("\n".join(rows))
    return [card.name for card in CARDS if not any(card.matches(url) for url in links)]


def main() -> int:
    failures = []
    for path in sorted(SKILLS.rglob("*.md")):
        for url in violations(path.read_text()):
            failures.append(
                f"{path.relative_to(SKILLS)}: {url}: unsupported card link or legacy Factory URL; "
                "use a documented card and resolve the object's Factory key"
            )
    for name in coverage_violations(REFERENCE.read_text()):
        failures.append(f"{REFERENCE.relative_to(SKILLS)}: missing Supported views row for {name}")
    if failures:
        print("\n".join(failures))
        return 1
    print("Chat card links use supported routes and every registered card has a Supported views row.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
