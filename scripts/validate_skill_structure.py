#!/usr/bin/env python3
"""Lint bundled skills using only the standard library.

Baseline entries identify a rule, file and offending content, not a line number.
Repeated identical entries are intentional: adding another occurrence must fail.
"""

import argparse
from collections import Counter
from dataclasses import asdict, dataclass
from html import unescape
import json
from pathlib import Path
import re
import unicodedata
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "plugins/islo/skills"
BASELINE = ROOT / "scripts/skill_structure_baseline.json"
FILLER = (
    "seamless", "robust", "leverage", "delve", "comprehensive", "crucial",
    "it's important to note", "in order to", "please note",
)
FILLER_RE = re.compile(
    r"\b(?:" + "|".join(r"\s+".join(map(re.escape, phrase.split())) for phrase in FILLER) + r")\b",
    re.IGNORECASE,
)
DESTINATION = r'<[^>\n]*>|(?:\\.|[^\s()<>]|\((?:\\.|[^()])*\))+'
LABEL = r'\[((?:\\.|[^\[\]\n]|\[[^\]\n]*\])*)\]'
INLINE_LINK = re.compile(
    LABEL + r'\(\s*(' + DESTINATION + r')(?:\s+(?:"[^"\n]*"|\x27[^\x27\n]*\x27|\([^()\n]*\)))?\s*\)'
)
DEFINITION = re.compile(r'^ {0,3}\[([^\]]+)\]:\s*(' + DESTINATION + r')', re.M)
REFERENCE_LINK = re.compile(LABEL + r'(?:\[([^\]\n]*)\])?')


@dataclass(frozen=True, order=True)
class Violation:
    path: str
    rule: str
    detail: str

    def as_dict(self):
        return asdict(self)


def without_fences(text):
    """Preserve line numbers while masking backtick and tilde fenced blocks."""
    output = []
    fence = None
    for line in text.splitlines():
        if fence:
            if re.fullmatch(r" {0,3}" + re.escape(fence[0]) + "{" + str(len(fence)) + r",}\s*", line):
                fence = None
            output.append("")
            continue
        opening = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
        if opening and not (opening[1][0] == "`" and "`" in opening[2]):
            fence = opening[1]
            output.append("")
        else:
            output.append(line)
    return "\n".join(output)


def scalar(value):
    """Read the plain and quoted YAML string scalars used by skill metadata."""
    value = value.strip()
    if value.startswith('"'):
        return json.loads(value)
    if value.startswith("'"):
        if not value.endswith("'") or re.search(r"(?<!')'(?!')", value[1:-1]):
            raise ValueError("unclosed single-quoted scalar")
        return value[1:-1].replace("''", "'")
    value = re.split(r"\s+#", value, maxsplit=1)[0].rstrip()
    if value[:1] in ("[", "{", "&", "*", "!", "|", ">", "@", "`") or re.search(r":\s", value):
        raise ValueError("expected a string scalar")
    if value.lower() in ("null", "~", "true", "false") or re.fullmatch(r"[-+]?\d+(?:\.\d+)?", value):
        raise ValueError("expected a string scalar")
    return value


def frontmatter(text):
    match = re.match(r"\A---\n(.*?)\n---(?:\n|$)", text, re.S)
    if not match:
        raise ValueError("missing YAML frontmatter")
    fields = {}
    lines = match[1].splitlines()
    for index, line in enumerate(lines):
        field = re.match(r"^(name|description):(?:\s+(.*))?$", line)
        if not field:
            continue
        key, value = field[1], field[2] or ""
        if key in fields:
            raise ValueError(f"duplicate {key}")
        if re.fullmatch(r"[>|][+-]?", value):
            body = []
            for following in lines[index + 1:]:
                if following and not following[0].isspace():
                    break
                body.append(following.strip())
            fields[key] = (" " if value[0] == ">" else "\n").join(body)
        else:
            fields[key] = scalar(value)
    return fields


def normalize_label(label):
    return " ".join(label.split()).casefold()


def local_links(text):
    """Read inline/image links and full, collapsed, or shortcut reference links."""
    text = re.sub(r"(`+).*?\1", "", without_fences(text))
    definitions = {normalize_label(m[1]): m[2] for m in DEFINITION.finditer(text)}
    text = DEFINITION.sub("", text)
    targets = [m[2] for m in INLINE_LINK.finditer(text)]
    text = INLINE_LINK.sub("", text)
    for match in REFERENCE_LINK.finditer(text):
        label = normalize_label(match[2] or match[1])
        if label in definitions:
            targets.append(definitions[label])
    for target in targets:
        target = target.removeprefix("<").removesuffix(">")
        target = re.sub(r"\\([!\"#$%&'()*+,\-./:;<=>?@\[\]^_`{|}~])", r"\1", target)
        parsed = urlsplit(target)
        # Site-rooted app routes are URLs, not paths relative to this document.
        if not parsed.scheme and not parsed.netloc and not parsed.path.startswith("/"):
            yield target, unquote(parsed.path), unquote(parsed.fragment)


def anchors(text):
    text = re.sub(r"\A---\n.*?\n---(?:\n|$)", "", without_fences(text), count=1, flags=re.S)
    result = set(re.findall(r'<[a-zA-Z][^>]*\b(?:id|name)=["\x27]([^"\x27]+)["\x27]', text))
    lines = text.splitlines()
    for index, line in enumerate(lines):
        heading = re.match(r"^ {0,3}#{1,6}\s+(.+?)\s*#*\s*$", line)
        if heading:
            title = heading[1]
        elif index + 1 < len(lines) and line.strip() and re.fullmatch(r" {0,3}(?:=+|-+)\s*", lines[index + 1]):
            title = line.strip()
        else:
            continue
        title = re.sub(r"<[^>]*>", "", title)
        title = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", title)
        title = re.sub(r"(?<!\w)(_+)(.+?)\1(?!\w)", r"\2", title)
        title = unescape(title)
        slug = "".join(
            char for char in title.lower()
            if char in "_- " or unicodedata.category(char)[0] in "LN"
        ).replace(" ", "-")
        candidate, suffix = slug, 0
        while candidate in result:
            suffix += 1
            candidate = f"{slug}-{suffix}"
        result.add(candidate)
    return result


def has_top_toc(text):
    """A named TOC with a fragment link must appear within the first 30 lines."""
    top = "\n".join(without_fences(text).splitlines()[:30])
    inline = re.search(r"^\s*(?:table of contents|contents|on this page):\s*(.+)$", top, re.I | re.M)
    if inline and any(not path and fragment for _, path, fragment in local_links(inline[1])):
        return True
    heading = re.search(r"^ {0,3}#{1,6}\s+(?:table of contents|contents|on this page)\s*#*\s*$", top, re.I | re.M)
    if not heading:
        return False
    section = re.split(r"^ {0,3}#{1,6}\s", top[heading.end():], maxsplit=1, flags=re.M)[0]
    return any(not path and fragment for _, path, fragment in local_links(section))


def collect_violations(skills_root=SKILLS):
    skills_root = skills_root.resolve()
    findings = []

    def add(path, rule, detail):
        findings.append(Violation(path.relative_to(skills_root).as_posix(), rule, detail))

    for skill in sorted(path for path in skills_root.iterdir() if path.is_dir()):
        router = skill / "SKILL.md"
        if not router.is_file():
            add(router, "frontmatter", "missing SKILL.md")
            continue
        text = router.read_text(encoding="utf-8")
        try:
            metadata = frontmatter(text)
            name, description = metadata.get("name", ""), metadata.get("description", "")
            if not isinstance(name, str) or not re.fullmatch(r"[a-z0-9-]{1,64}", name) or name != skill.name:
                add(router, "frontmatter", "name must match the folder and use 1–64 lowercase letters, digits or hyphens")
            if not isinstance(description, str) or not description.strip() or len(description) > 1024:
                add(router, "frontmatter", "description must contain 1–1024 characters")
        except (ValueError, TypeError) as error:
            add(router, "frontmatter", str(error))
        if len(text.splitlines()) > 500:
            add(router, "skill-lines", "SKILL.md exceeds 500 lines")
        references = skill / "references"
        reference_files = {path.resolve() for path in references.rglob("*") if path.is_file()}
        indexed = {(router.parent / path).resolve() for _, path, _ in local_links(text) if path}
        for reference in sorted(reference_files - indexed):
            add(reference, "reference-index", "reference is not linked from SKILL.md")

        for source in sorted(set(skill.rglob("*.md")) | reference_files):
            try:
                content = source.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                # Binary reference assets still need a router link, but have no prose.
                if source.suffix.lower() == ".md":
                    raise
                continue
            prose = without_fences(content)
            if source.resolve() in reference_files and len(content.splitlines()) > 100 and not has_top_toc(content):
                add(source, "reference-toc", "reference over 100 lines needs a linked table of contents in its first 30 lines")
            for match in FILLER_RE.finditer(prose):
                # Normalize wrapped phrases and omit line numbers so unrelated
                # insertions do not churn the baseline.
                context_start = prose.rfind("\n", 0, match.start()) + 1
                context_end = prose.find("\n", match.end())
                context = prose[context_start:context_end if context_end >= 0 else len(prose)]
                add(source, "filler", " ".join(context.split()))
            for target, path, fragment in local_links(content):
                destination = (source.parent / path).resolve() if path else source.resolve()
                if source.resolve() in reference_files and path and destination in reference_files and destination != source.resolve():
                    add(source, "reference-chain", f"reference links to another reference: {target}")
                if not destination.exists():
                    add(source, "local-link", f"missing target: {target}")
                elif fragment and (not destination.is_file() or fragment not in anchors(destination.read_text(encoding="utf-8"))):
                    add(source, "local-link", f"missing anchor: {target}")
    return sorted(findings)


def baseline_diff(current, baseline):
    current, baseline = Counter(current), Counter(baseline)
    return sorted((current - baseline).elements()), sorted((baseline - current).elements())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skills-root", type=Path, default=SKILLS)
    parser.add_argument("--baseline", type=Path, default=BASELINE)
    args = parser.parse_args()
    try:
        entries = json.loads(args.baseline.read_text(encoding="utf-8"))
        if not isinstance(entries, list) or any(
            not isinstance(entry, dict) or set(entry) != {"path", "rule", "detail"}
            or any(not isinstance(value, str) for value in entry.values())
            for entry in entries
        ):
            raise ValueError("baseline must be a list of path/rule/detail string objects")
        baseline = [Violation(**entry) for entry in entries]
        findings = collect_violations(args.skills_root)
        new, stale = baseline_diff(findings, baseline)
    except (OSError, ValueError) as error:
        print(f"Cannot validate skill structure: {error}")
        return 1
    for label, violations in (("NEW", new), ("STALE (remove from baseline)", stale)):
        for finding in violations:
            print(f"{label} {finding.path} [{finding.rule}]: {finding.detail}")
    if new or stale:
        return 1
    print(f"Skill structure passed ({len(findings)} existing baselined violations).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
