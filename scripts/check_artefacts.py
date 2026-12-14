"""Find agent instructions, handoff notes and session logs in a repository.

EPSM repositories keep contributor guidance for people in ``CONTRIBUTING.md``
and the handbook. Files written as instructions for a coding tool, notes passed
between work sessions and logs of a session do not belong in a published
package. This check lists any it finds and exits with status 1.

Run it from the root of a Git repository with Python 3.11 or newer::

    python scripts/check_artefacts.py

It reads the files that Git tracks. List paths that may contain the wording,
such as a guide that explains this rule, in ``.github/artefact-check-ignore``,
one glob pattern per line. Lines starting with ``#`` are comments.
"""

from __future__ import annotations

import argparse
import fnmatch
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path


IGNORE_FILE = Path(".github/artefact-check-ignore")
MAX_TEXT_BYTES = 2_000_000
AGENTS_MAX_LINES = 15

#: Files and folders that exist only to instruct or record a coding tool.
ARTEFACT_PATHS = (
    "CLAUDE.md",
    "*/CLAUDE.md",
    "GEMINI.md",
    "*/GEMINI.md",
    ".claude/*",
    ".codex/*",
    ".cursor/*",
    ".cursorrules",
    ".windsurfrules",
    ".aider*",
    ".github/copilot-instructions.md",
    ".github/instructions/*",
    "*handoff*",
    "*hand-off*",
    "*session-log*",
    "*session_log*",
    "*session-notes*",
    "*session_notes*",
)

#: Wording that reads like instructions to a tool or notes between sessions.
ARTEFACT_WORDING = (
    re.compile(r"\bcoding agents?\b", re.IGNORECASE),
    re.compile(r"\bhand-?off notes?\b", re.IGNORECASE),
    re.compile(r"\bsession (?:logs?|notes?|summary)\b", re.IGNORECASE),
    re.compile(r"\bas an ai\b", re.IGNORECASE),
    re.compile(r"\b(?:generated|written) (?:by|with) (?:claude|codex|chatgpt|copilot)\b", re.IGNORECASE),
    re.compile(r"(?<![\w/.-])(?:claude|codex)/[a-z0-9]", re.IGNORECASE),
)


@dataclass(frozen=True)
class Finding:
    """One artefact: the file, the line (0 for the whole file) and why."""

    path: str
    line: int
    reason: str

    def __str__(self) -> str:
        where = f"{self.path}:{self.line}" if self.line else self.path
        return f"{where}: {self.reason}"


def tracked_files(root: Path) -> list[str]:
    """Return the paths Git tracks under ``root``, relative to it."""
    result = subprocess.run(
        ["git", "ls-files", "-z"], cwd=root, check=True, capture_output=True
    )
    return [name for name in result.stdout.decode("utf-8").split("\0") if name]


def ignore_patterns(root: Path) -> list[str]:
    """Read the repository's ignore patterns, if it has any."""
    path = root / IGNORE_FILE
    if not path.is_file():
        return []
    lines = path.read_text(encoding="utf-8").splitlines()
    return [line.strip() for line in lines if line.strip() and not line.startswith("#")]


def matches(path: str, patterns: tuple[str, ...] | list[str]) -> bool:
    """Return whether ``path`` or its file name matches one of ``patterns``."""
    name = path.rsplit("/", 1)[-1]
    return any(
        fnmatch.fnmatch(path.lower(), pattern.lower())
        or fnmatch.fnmatch(name.lower(), pattern.lower())
        for pattern in patterns
    )


def read_text(path: Path) -> str | None:
    """Return the file's text, or ``None`` for binary or very large files."""
    if path.stat().st_size > MAX_TEXT_BYTES:
        return None
    data = path.read_bytes()
    if b"\0" in data:
        return None
    return data.decode("utf-8", errors="replace")


def check_file(root: Path, path: str) -> list[Finding]:
    """Return the artefacts found in one tracked file."""
    if path == IGNORE_FILE.as_posix():
        return []
    if matches(path, ARTEFACT_PATHS):
        return [Finding(path, 0, "file for a coding tool or session; remove it")]
    full = root / path
    if not full.is_file():
        return []
    text = read_text(full)
    if text is None:
        return []
    findings = []
    if path.rsplit("/", 1)[-1] == "AGENTS.md":
        lines = [line for line in text.splitlines() if line.strip()]
        if len(lines) > AGENTS_MAX_LINES:
            findings.append(
                Finding(path, 0, "AGENTS.md should only point to CONTRIBUTING.md")
            )
    for number, line in enumerate(text.splitlines(), start=1):
        for pattern in ARTEFACT_WORDING:
            match = pattern.search(line)
            if match:
                findings.append(Finding(path, number, f"agent or session wording: {match.group(0)!r}"))
                break
    return findings


def check_repository(root: Path) -> list[Finding]:
    """Return every artefact in the repository at ``root``."""
    ignored = ignore_patterns(root)
    findings = []
    for path in tracked_files(root):
        if ignored and matches(path, ignored):
            continue
        findings.extend(check_file(root, path))
    return findings


def main(argv: list[str] | None = None) -> int:
    """Run the check and print each finding."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("root", nargs="?", default=".", help="repository root")
    arguments = parser.parse_args(argv)
    root = Path(arguments.root).resolve()
    findings = check_repository(root)
    for finding in findings:
        print(finding)
    if findings:
        print(
            f"Found {len(findings)} agent or session artefact(s). Remove them, "
            f"rewrite them for people, or list a deliberate exception in {IGNORE_FILE}.",
            file=sys.stderr,
        )
        return 1
    print("No agent or session artefacts found.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
