"""Check that the artefact check finds tool files and session wording.

The tests build small Git repositories in temporary folders. They need Git but
no network access.
"""

from __future__ import annotations

import io
import subprocess
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from scripts import check_artefacts


class ArtefactCheck(unittest.TestCase):
    """Agent files and session notes fail; ordinary documentation passes."""

    def findings(self, files: dict[str, str]) -> list[str]:
        """Return the findings for a repository holding ``files``."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name, content in files.items():
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding="utf-8")
            subprocess.run(["git", "init", "-q"], cwd=root, check=True)
            subprocess.run(["git", "add", "-A"], cwd=root, check=True)
            return [str(item) for item in check_artefacts.check_repository(root)]

    def test_ordinary_documentation_passes(self) -> None:
        found = self.findings(
            {
                "README.md": "# Package\n\nRun a building simulation.\n",
                "src/package/session.py": "class Session:\n    pass\n",
            }
        )
        self.assertEqual(found, [])

    def test_tool_files_fail(self) -> None:
        found = self.findings(
            {
                "CLAUDE.md": "Rules.\n",
                ".cursor/rules.md": "Rules.\n",
                "docs/handoff-2026-10-01.md": "Next steps.\n",
            }
        )
        self.assertEqual(len(found), 3)
        self.assertTrue(all("remove it" in item for item in found))

    def test_session_wording_fails_with_line_number(self) -> None:
        found = self.findings({"docs/notes.md": "Intro.\nThis session log lists runs.\n"})
        self.assertEqual(len(found), 1)
        self.assertIn("docs/notes.md:2", found[0])

    def test_tool_branch_names_fail(self) -> None:
        found = self.findings({"docs/plan.md": "Work on `codex/read-weather`.\n"})
        self.assertEqual(len(found), 1)

    def test_short_agents_pointer_passes(self) -> None:
        found = self.findings(
            {"AGENTS.md": "# Contributing\n\nFollow [CONTRIBUTING.md](CONTRIBUTING.md).\n"}
        )
        self.assertEqual(found, [])

    def test_long_agents_file_fails(self) -> None:
        body = "# Rules\n" + "".join(f"- Rule {number}.\n" for number in range(20))
        found = self.findings({"AGENTS.md": body})
        self.assertEqual(len(found), 1)
        self.assertIn("CONTRIBUTING.md", found[0])

    def test_ignore_file_allows_deliberate_exceptions(self) -> None:
        found = self.findings(
            {
                ".github/artefact-check-ignore": "# Explains the rule\ndocs/branches.md\n",
                "docs/branches.md": "Do not use `claude/` or `codex/` prefixes, e.g. claude/x.\n",
            }
        )
        self.assertEqual(found, [])

    def test_main_returns_one_when_artefacts_exist(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "CLAUDE.md").write_text("Rules.\n", encoding="utf-8")
            subprocess.run(["git", "init", "-q"], cwd=root, check=True)
            subprocess.run(["git", "add", "-A"], cwd=root, check=True)
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                status = check_artefacts.main([str(root)])
        self.assertEqual(status, 1)


if __name__ == "__main__":
    unittest.main()
