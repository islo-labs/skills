"""Lint bundled Line examples for the rules line-best-practices.md teaches.

Schema validation cannot see these mistakes: a Line can be schema-valid and
still loop forever, hide a failure behind an `always` edge to `done`, or skip
the standard stage summary. Good examples must pass every rule. Each anti-example must break
exactly the rule named in EXPECTED_BAD (or none, when its defect is semantic, such
as a wrong selector scope), so every good/bad pair differs in one way. Run with no arguments from the repository root.
"""

from __future__ import annotations

import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "plugins/islo/skills/islo-create-lines"
GOOD = SKILL / "lines-good-examples"
BAD = SKILL / "lines-bad-examples"

# Anti-example file -> rule it must violate.
EXPECTED_BAD = {
    "missing-summary.line.toml": "stage-summary",
    "unbounded-review-loop.line.toml": "bounded-loop",
    "always-done.line.toml": "no-blind-done",
    "sandbox-handoff.line.toml": "typed-handoff",
}

HEADER_FIELDS = ("Use case:", "Level:", "Final deliverable:", "Teaches:")


def decision_agents() -> set[str]:
    names = set()
    for path in GOOD.glob("*.agent.toml"):
        agent = tomllib.loads(path.read_text())
        if agent.get("type") == "decision":
            names.add(agent["name"])
    return names


def lint(path: Path, decisions: set[str]) -> list[tuple[str, str]]:
    line = tomllib.loads(path.read_text())
    stages = line.get("stages", [])
    order = {stage["id"]: index for index, stage in enumerate(stages)}
    transitions = line.get("transitions", [])
    problems: list[tuple[str, str]] = []

    if not line.get("line", {}).get("description"):
        problems.append(("description", "[line] has no one-sentence description of what the Line does"))

    limits = line.get("limits", {})
    for key in ("max_iterations", "timeout"):
        if key not in limits:
            problems.append(("limits", f"[limits] is missing {key}"))

    for stage in stages:
        if stage.get("agent") in decisions:
            continue
        summary = stage.get("outputs", {}).get("summary")
        if not summary or summary.get("type") != "string" or not summary.get("required"):
            problems.append(("stage-summary", f"stage {stage['id']} lacks a required string summary output"))

    for transition in transitions:
        source, target = transition.get("from"), transition.get("to")
        sources = source if isinstance(source, list) else [source]
        if transition.get("type") != "conditional" or not isinstance(target, str):
            continue
        if target in order and any(s in order and order[target] <= order[s] for s in sources):
            if "max_iterations" not in transition:
                problems.append(("bounded-loop", f"back-edge {transition['id']} has no max_iterations"))
        if target == "done" and transition.get("when", {}).get("op") == "always" and "trigger" not in sources:
            problems.append(("no-blind-done", f"{transition['id']} routes to done unconditionally"))

    # A stage reached from another stage must receive its work as typed params,
    # not by reading files an earlier stage left in a shared sandbox.
    downstream = {
        t.get("to") for t in transitions
        if isinstance(t.get("to"), str) and t.get("from") not in ("trigger", "wait")
    }
    for stage in stages:
        if stage["id"] in downstream and not stage.get("params"):
            problems.append(("typed-handoff", f"stage {stage['id']} is reached from another stage but declares no params"))

    to_wait = any(t.get("to") == "wait" for t in transitions)
    resumes = [t for t in transitions if t.get("from") == "wait" and t.get("type") == "agentic"]
    if to_wait and len(resumes) != 1:
        problems.append(("wait-resume", "a Line that parks at wait needs exactly one agentic transition from wait"))
    return problems


def header_problems(path: Path) -> list[str]:
    head = "\n".join(l for l in path.read_text().splitlines() if l.startswith("#"))
    return [f"{path.name}: header comment lacks '{f}'" for f in HEADER_FIELDS if f not in head]


def main() -> int:
    decisions = decision_agents()
    failures: list[str] = []
    readme = (GOOD / "README.md").read_text()
    for path in sorted(GOOD.glob("*.line.toml")):
        for rule, message in lint(path, decisions):
            failures.append(f"{path.name}: [{rule}] {message}")
        failures.extend(header_problems(path))
        if f"]({path.name})" not in readme:
            failures.append(f"{path.name}: not listed in lines-good-examples/README.md")
    for path in sorted(GOOD.glob("*.agent.toml")):
        if f"]({path.name})" not in readme:
            failures.append(f"{path.name}: not listed in lines-good-examples/README.md")

    bad_readme = (BAD / "README.md").read_text()
    for path in sorted(BAD.glob("*.line.toml")):
        if f"]({path.name})" not in bad_readme:
            failures.append(f"{path.name}: not listed in lines-bad-examples/README.md")
    # Each anti-example differs from good practice in exactly one way, so a
    # reader (or model) learns the defect, not a pile of incidental ones.
    for path in sorted(BAD.glob("*.line.toml")):
        rules = {r for r, _ in lint(path, decisions)}
        expected = {EXPECTED_BAD[path.name]} if path.name in EXPECTED_BAD else set()
        if rules != expected:
            failures.append(
                f"bad/{path.name}: expected structural violations {sorted(expected) or 'none'}, found {sorted(rules) or 'none'}"
            )

    for failure in failures:
        print(f"FAIL {failure}")
    if not failures:
        print("Line example contracts: OK")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
