"""Offline fixtures for the skill structure rules, baseline, and CI auth guard."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import textwrap
import unittest

import validate_skill_structure as validator


class StructureTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.skill = self.root / "example"
        self.router = self.write("SKILL.md", "---\nname: example\ndescription: Explain the example.\n---\n\n# Example\n")

    def write(self, name, content):
        path = self.skill / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    def append(self, content):
        self.router.write_text(self.router.read_text() + content, encoding="utf-8")

    def rules(self):
        return [finding.rule for finding in validator.collect_violations(self.root)]

    def test_valid_skill_and_metadata_boundaries(self):
        self.assertEqual(self.rules(), [])
        name = "a" * 64
        self.skill.rename(self.root / name)
        self.skill = self.root / name
        self.write("SKILL.md", f"---\nname: {name}\ndescription: {'x' * 1024}\n---\n")
        self.assertEqual(self.rules(), [])

    def test_frontmatter_failures(self):
        cases = [
            "# Missing metadata\n",
            "---\nname: example\n---\n",
            "---\nname: example\ndescription: ''\n---\n",
            "---\nname: Example\ndescription: Text\n---\n",
            "---\nname: other\ndescription: Text\n---\n",
            "---\nname: example\ndescription: " + "x" * 1025 + "\n---\n",
            "---\nname: example\ndescription: [unfinished\n---\n",
            "---\nname: example\nname: example\ndescription: Text\n---\n",
        ]
        for content in cases:
            with self.subTest(content=content[:60]):
                self.write("SKILL.md", content)
                self.assertIn("frontmatter", self.rules())
        for name in ("a" * 65, "has_under", "UPPER", "space name"):
            with self.subTest(name=name):
                old_skill = self.skill
                self.skill = self.skill.rename(self.root / name)
                try:
                    self.write("SKILL.md", f"---\nname: {name}\ndescription: Text\n---\n")
                    self.assertIn("frontmatter", self.rules())
                finally:
                    self.skill.rename(old_skill)
                self.skill = old_skill

    def test_quoted_and_block_descriptions(self):
        for description in ('"A description: with punctuation."', "'It''s a description.'", ">\n  A folded\n  description.", "|-\n  A literal description."):
            with self.subTest(description=description):
                self.write("SKILL.md", f"---\nname: example\ndescription: {description}\n---\n")
                self.assertEqual(self.rules(), [])

    def test_missing_router(self):
        self.router.unlink()
        self.assertIn("frontmatter", self.rules())

    def test_router_line_limit(self):
        self.append("\n" * (500 - len(self.router.read_text().splitlines())))
        self.assertEqual(self.rules(), [])
        self.append("\n")
        self.assertIn("skill-lines", self.rules())

    def test_every_reference_file_needs_a_direct_router_link(self):
        self.write("references/nested/data.txt", "Example\n")
        self.assertIn("reference-index", self.rules())
        self.append("[Data](references/nested/data.txt)\n")
        self.assertEqual(self.rules(), [])

    def test_text_references_and_binary_assets(self):
        self.append("[Text](references/a.txt) [Asset](references/image.png)\n")
        self.write("references/a.txt", "# A\n" + "\n" * 100)
        asset = self.write("references/image.png", "")
        asset.write_bytes(b"\x89PNG\r\n\x1a\n")
        self.assertIn("reference-toc", self.rules())
        self.write("references/a.txt", "# A\nContents: [A](#a)\n" + "\n" * 100)
        self.assertEqual(self.rules(), [])

    def test_reference_chains_but_not_own_anchors_or_other_skills(self):
        self.append("[A](references/a.md) [B](references/b.md)\n")
        a = self.write("references/a.md", "# A\n[Self](#a) [Self file](a.md#a) [Router](../SKILL.md)\n")
        self.write("references/b.md", "# B\n")
        self.assertEqual(self.rules(), [])
        a.write_text(a.read_text() + "[B](b.md)\n")
        self.assertIn("reference-chain", self.rules())
        a.write_text("# A\n[Other](../../other/references/c.md)\n")
        other = self.root / "other"
        (other / "references").mkdir(parents=True)
        (other / "SKILL.md").write_text("---\nname: other\ndescription: Text\n---\n[C](references/c.md)\n")
        (other / "references/c.md").write_text("# C\n")
        self.assertEqual(self.rules(), [])

    def test_reference_table_of_contents_threshold_and_position(self):
        self.append("[A](references/a.md)\n")
        self.write("references/a.md", "# A\n" + "\n" * 99)
        self.assertEqual(self.rules(), [])
        self.write("references/a.md", "# A\n" + "\n" * 100)
        self.assertIn("reference-toc", self.rules())
        for heading in ("## Contents", "## Table of contents", "## On this page"):
            self.write("references/a.md", f"# A\n\n{heading}\n- [Details](#details)\n\n## Details\n" + "\n" * 101)
            self.assertEqual(self.rules(), [])
        self.write("references/a.md", "# A\nContents: [Details](#details)\n\n## Details\n" + "\n" * 101)
        self.assertEqual(self.rules(), [])
        self.write("references/a.md", "# A\n" + "\n" * 50 + "## Contents\n- [Details](#details)\n## Details\n" + "\n" * 101)
        self.assertIn("reference-toc", self.rules())
        self.write("references/a.md", "# A\n## Contents\n" + "\n" * 101)
        self.assertIn("reference-toc", self.rules())

    def test_local_links_and_anchors(self):
        self.append("[Guide](guide.md#some-heading) [Local](#example) [External](https://example.com/no-such-page#x) [Email](mailto:somebody@example.com) [App](/settings/environments)\n")
        self.write("guide.md", "# Some `heading`\n")
        self.assertEqual(self.rules(), [])
        self.append("[Missing](missing.md)\n[Bad anchor](guide.md#missing)\n[Bad self](#missing)\n")
        self.assertEqual(self.rules().count("local-link"), 3)

    def test_markdown_link_forms_and_heading_ids(self):
        self.append("[Space](<guide (one).md#héllo-world>) [Title](guide%20%28one%29.md#duplicate-1 \"Title\")\n[Full][target] [target][] [target]\n![Image](picture.png)\n[target]: guide%20%28one%29.md#custom\n")
        self.write("guide (one).md", '# Héllo, **world**!\n## Duplicate\n## Duplicate\n<a id="custom"></a>\n')
        self.write("picture.png", "image fixture")
        self.assertEqual(self.rules(), [])
        self.append("[Broken][bad]\n[bad]: absent.md\n[Short]\n[Short]: #absent\n")
        self.assertEqual(self.rules().count("local-link"), 2)

    def test_reference_style_links_index_and_chain(self):
        self.write("references/a.md", "# A\n")
        self.append("[A][ref]\n[ref]: references/a.md\n")
        self.assertEqual(self.rules(), [])
        self.write("references/b.md", "# B\n[A][a]\n[a]: a.md\n")
        self.append("[B](references/b.md)\n")
        self.assertIn("reference-chain", self.rules())

    def test_setext_headings_and_duplicate_slug_collisions(self):
        self.append("[Heading](#setext-heading) [Third](#repeat-2)\nSetext heading\n---\n# Repeat\n# Repeat-1\n# Repeat\n")
        self.assertEqual(self.rules(), [])

    def test_heading_markup_entities_and_frontmatter(self):
        self.append('[Styled](#some-emphasis--more) [HTML](#custom)\n# Some _emphasis_ &amp; more\n<div id="custom"></div>\n')
        self.assertEqual(self.rules(), [])
        self.append("[Metadata is not a heading](#description-explain-the-example)\n")
        self.assertIn("local-link", self.rules())

    def test_filler_list_case_boundaries_and_wrapped_phrase(self):
        for phrase in validator.FILLER:
            with self.subTest(phrase=phrase):
                self.write("notes.md", phrase.upper() + "\n")
                self.assertIn("filler", self.rules())
        self.write("notes.md", "Crucially leveraging robustness and seamlessly composed delves.\n")
        self.assertEqual(self.rules(), [])
        self.write("notes.md", "In order\nto finish.\n")
        self.assertIn("filler", self.rules())

    def test_fenced_code_is_skipped(self):
        self.append("```markdown\nseamless [Missing](absent.md)\n~~~\n```\n   ~~~~text\nrobust [Missing](absent.md)\n~~~\n   ~~~~\n")
        self.assertEqual(self.rules(), [])
        self.append("seamless\n")
        self.assertEqual(self.rules(), ["filler"])

    def test_baseline_counts_new_stale_and_line_number_independence(self):
        self.append("seamless\n")
        baseline = validator.collect_violations(self.root)
        self.assertEqual(validator.baseline_diff(baseline, baseline), ([], []))
        self.append("seamless\n")
        new, stale = validator.baseline_diff(validator.collect_violations(self.root), baseline)
        self.assertEqual((len(new), len(stale)), (1, 0))
        self.write("SKILL.md", self.router.read_text().replace("seamless\n", "\n"))
        new, stale = validator.baseline_diff(validator.collect_violations(self.root), baseline)
        self.assertEqual((len(new), len(stale)), (0, 1))
        self.append("\nseamless\n")
        self.assertEqual(validator.baseline_diff(validator.collect_violations(self.root), baseline), ([], []))

    def test_command_exit_codes_and_baseline_file(self):
        script = Path(validator.__file__)
        baseline = self.root / "baseline.json"
        baseline.write_text("[]\n")
        command = [sys.executable, str(script), "--skills-root", str(self.root), "--baseline", str(baseline)]
        def run():
            return subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(run().returncode, 0)
        self.append("seamless\n")
        result = run()
        self.assertEqual(result.returncode, 1)
        self.assertIn("NEW", result.stdout)
        baseline.write_text(json.dumps([finding.as_dict() for finding in validator.collect_violations(self.root)]))
        self.assertEqual(run().returncode, 0)
        self.write("SKILL.md", self.router.read_text().replace("seamless", "clear"))
        self.assertIn("STALE", run().stdout)
        baseline.write_text("{}")
        self.assertNotEqual(run().returncode, 0)


class WorkflowTests(unittest.TestCase):
    def test_manifests_job_runs_structure_checks(self):
        workflow = (Path(__file__).resolve().parents[1] / ".github/workflows/ci.yml").read_text()
        manifests = workflow.split("\n  manifests:\n", 1)[1].split("\n  skills:\n", 1)[0]
        self.assertIn("python3 scripts/validate_skill_structure.py", manifests)
        self.assertIn("python3 scripts/test_validate_skill_structure.py", manifests)

    def test_cli_job_skip_condition_and_missing_key_failure(self):
        workflow = (Path(__file__).resolve().parents[1] / ".github/workflows/ci.yml").read_text()
        job = workflow.split("\n  skills:\n", 1)[1]
        self.assertIn("if: ${{ github.event_name != 'pull_request' || !github.event.pull_request.head.repo.fork }}", job)
        run = textwrap.dedent(job.split("        run: |\n", 1)[1])
        env = dict(os.environ, ISLO_API_KEY="")
        result = subprocess.run(["bash", "-e", "-c", run], env=env, capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn("ISLO_API_KEY", result.stdout + result.stderr)
        self.assertNotIn("skipping", result.stdout + result.stderr)
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            scripts = root / "plugins/islo/skills/factory-lines/scripts"
            scripts.mkdir(parents=True)
            for name in ("commands", "examples"):
                (scripts / f"validate_{name}.sh").write_text(f"echo validated-{name}\n")
            curl = root / "curl"
            curl.write_text("#!/bin/sh\nexit 0\n")
            curl.chmod(0o755)
            env.update(ISLO_API_KEY="fixture", PATH=f"{root}:{env['PATH']}", HOME=str(root))
            result = subprocess.run(["bash", "-e", "-c", run], cwd=root, env=env, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("validated-commands", result.stdout)
            self.assertIn("validated-examples", result.stdout)


if __name__ == "__main__":
    unittest.main()
