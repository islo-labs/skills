"""Check that expected missing resources do not hide other Line errors."""

import os
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "plugins/islo/skills/factory-lines/scripts/validate_examples.sh"
REFERENCES = ROOT / "plugins/islo/skills/factory-lines/references"


def run_validator(
    mixed_errors: bool, missing_agent_type=None
) -> subprocess.CompletedProcess[str]:
    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary)
        scripts = root / "scripts"
        refs = root / "references"
        scripts.mkdir()
        refs.mkdir()
        shutil.copy2(SCRIPT, scripts / SCRIPT.name)
        shutil.copy2(REFERENCES / "line-manifest.md", refs / "line-manifest.md")
        shutil.copy2(REFERENCES / "triggers.md", refs / "triggers.md")
        shutil.copy2(REFERENCES / "create-a-line.md", refs / "create-a-line.md")
        agents = refs / "agents-and-managers.md"
        shutil.copy2(REFERENCES / agents.name, agents)
        good = root / "lines-good-examples"
        bad = root / "lines-bad-examples"
        good.mkdir()
        bad.mkdir()
        (good / "bundled-good.line.toml").write_text(
            '[line]\nname = "bundled-good"\n'
        )
        (bad / "intentional-bad.line.toml").write_text(
            '[line]\nname = "intentional-bad"\n'
        )
        if missing_agent_type is not None:
            replacement_type = "script" if missing_agent_type == "prompt" else "prompt"
            for reference in refs.glob("*.md"):
                contents = reference.read_text()
                contents = contents.replace(
                    f'type = "{missing_agent_type}"', f'type = "{replacement_type}"'
                )
                reference.write_text(contents)
        stub = root / "islo"
        extra = 'echo "Error: malformed transition"' if mixed_errors else ":"
        stub.write_text(
            "#!/bin/sh\n"
            "if [ \"$1 $2 $3\" = \"factory line validate\" ]; then\n"
            "  if grep -q 'intentional-bad' \"$4\"; then\n"
            "    echo \"Error: an intentional anti-example reached deployment validation\"\n"
            "    exit 1\n"
            "  fi\n"
            "  if echo \"$4\" | grep -q 'create-a-line'; then\n"
            "    grep -q '{{unique_suffix}}' \"$4\" && exit 2\n"
            "    grep -q 'isolated-agent-check-validation' \"$4\" || exit 2\n"
            "    echo \"Error: Invalid request parameters\"\n"
            "    echo \"  Hint: stage 'check' references unknown Agent 'existing-agent'\"\n"
            f"    {extra}\n"
            "    exit 1\n"
            "  fi\n"
            "  echo \"Error: Invalid request parameters\"\n"
            "  echo \"  Hint: manager.agent references unknown Agent 'reviewer'\"\n"
            f"  {extra}\n"
            "  exit 1\n"
            "fi\n"
            "exit 0\n"
        )
        stub.chmod(0o755)
        env = {**os.environ, "PATH": f"{root}:{os.environ['PATH']}"}
        return subprocess.run(
            ["bash", str(scripts / SCRIPT.name)],
            text=True,
            capture_output=True,
            env=env,
            check=False,
        )


clean = run_validator(False)
assert clean.returncode == 0, clean.stdout
assert "create-a-line-1.toml (Agent schema valid" in clean.stdout
assert "bundled-good.line.toml (Agent schema valid" in clean.stdout
assert "intentional-bad.line.toml (intentional anti-example; parse only)" in clean.stdout
mixed = run_validator(True)
assert mixed.returncode != 0, mixed.stdout
assert "malformed transition" in mixed.stdout
missing_prompt = run_validator(False, "prompt")
assert missing_prompt.returncode != 0, missing_prompt.stdout
assert "expected prompt, script, and decision Agent fixtures" in missing_prompt.stderr
missing_script = run_validator(False, "script")
assert missing_script.returncode != 0, missing_script.stdout
assert "expected prompt, script, and decision Agent fixtures" in missing_script.stderr
missing_decision = run_validator(False, "decision")
assert missing_decision.returncode != 0, missing_decision.stdout
assert "expected prompt, script, and decision Agent fixtures" in missing_decision.stderr
print("Manager fixture diagnostics: OK")
