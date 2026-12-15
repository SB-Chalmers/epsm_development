"""Give a repository the shared EPSM labels and list issues without a kind label.

Every EPSM repository uses the same labels for the kind of work, its status and
triage, listed in ``docs/labels.json``. A repository may add its own area labels.
This script creates any shared label a repository lacks and corrects the colour
and description of those it has. It never deletes or renames a label, so area
labels and labels already on issues stay as they are.

It then lists the open issues that have no kind label, so that each can be given
one by hand.

Run it with Python 3.11 or newer and a signed-in GitHub CLI (``gh``)::

    python scripts/sync_labels.py SB-Chalmers/epsm_db --dry-run
    python scripts/sync_labels.py SB-Chalmers/epsm_db
    python scripts/sync_labels.py SB-Chalmers/epsm_db --check

``--dry-run`` prints the changes without making them. ``--check`` makes no
changes and exits with status 1 if a shared label is missing or differs, or an
open issue has no kind label.

The file uses the same fields as the ``github-label-sync`` tool (``name``,
``color``, ``description``), plus ``group`` to mark the kind labels.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Any
from urllib.parse import quote

LABELS = Path(__file__).resolve().parents[1] / "docs" / "labels.json"


def load_labels(path: Path = LABELS) -> list[dict[str, str]]:
    """Read the shared label list.

    Parameters
    ----------
    path : pathlib.Path
        JSON file with a list of objects holding ``name``, ``color``,
        ``description`` and ``group``.

    Returns
    -------
    list of dict
        The labels in file order.
    """
    labels = json.loads(path.read_text(encoding="utf-8"))
    names = [label["name"].casefold() for label in labels]
    if len(names) != len(set(names)):
        raise ValueError(f"{path} names a label twice")
    return labels


def plan(existing: list[dict[str, Any]], wanted: list[dict[str, str]]) -> list[tuple]:
    """Work out which labels to create and which to correct.

    GitHub compares label names without case, so this does too.

    Parameters
    ----------
    existing : list of dict
        The repository's labels as GitHub returns them.
    wanted : list of dict
        The shared labels.

    Returns
    -------
    list of tuple
        ``("create", label)`` or ``("update", current_name, label)`` for each
        change, in the order of ``wanted``.

    Examples
    --------
    >>> plan([{"name": "Bug", "color": "d73a4a", "description": "Broken"}],
    ...      [{"name": "bug", "color": "d73a4a", "description": "Broken"},
    ...       {"name": "roadmap", "color": "5319E7", "description": "Tracking"}])
    [('create', {'name': 'roadmap', 'color': '5319E7', 'description': 'Tracking'})]
    """
    current = {label["name"].casefold(): label for label in existing}
    actions: list[tuple] = []
    for label in wanted:
        have = current.get(label["name"].casefold())
        if have is None:
            actions.append(("create", label))
        elif (
            have["color"].casefold() != label["color"].casefold()
            or (have.get("description") or "") != label["description"]
        ):
            actions.append(("update", have["name"], label))
    return actions


def without_kind(issues: list[dict[str, Any]], wanted: list[dict[str, str]]) -> list[int]:
    """Return the numbers of open issues that have no kind label.

    Pull requests, which the issues API also returns, are left out.

    Examples
    --------
    >>> without_kind([{"number": 1, "labels": [{"name": "Bug"}]},
    ...               {"number": 2, "labels": [{"name": "phase-1"}]},
    ...               {"number": 3, "labels": [], "pull_request": {}}],
    ...              [{"name": "bug", "group": "kind"}])
    [2]
    """
    kinds = {label["name"].casefold() for label in wanted if label.get("group") == "kind"}
    return [
        issue["number"]
        for issue in issues
        if "pull_request" not in issue
        and not any(label["name"].casefold() in kinds for label in issue["labels"])
    ]


def gh(*args: str) -> Any:
    """Call ``gh api`` and return the decoded JSON answer."""
    result = subprocess.run(["gh", "api", *args], check=True, capture_output=True, text=True)
    return json.loads(result.stdout) if result.stdout.strip() else None


def pages(path: str) -> list[dict[str, Any]]:
    """Read every page of a GitHub list endpoint."""
    items: list[dict[str, Any]] = []
    page = 1
    while True:
        batch = gh(f"{path}{'&' if '?' in path else '?'}per_page=100&page={page}")
        items += batch
        if len(batch) < 100:
            return items
        page += 1


def main(argv: list[str] | None = None) -> int:
    """Run the command line."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("repository", help="owner/name, for example SB-Chalmers/epsm_db")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="print changes only")
    mode.add_argument("--check", action="store_true", help="exit 1 if anything is missing")
    parser.add_argument("--labels", type=Path, default=LABELS, help="shared label file")
    args = parser.parse_args(argv)

    wanted = load_labels(args.labels)
    repo = args.repository
    actions = plan(pages(f"repos/{repo}/labels"), wanted)
    for action in actions:
        label = action[-1]
        fields = ["-f", f"color={label['color']}", "-f", f"description={label['description']}"]
        if action[0] == "create":
            print(f"create {label['name']}")
            if not (args.dry_run or args.check):
                gh("-X", "POST", f"repos/{repo}/labels", "-f", f"name={label['name']}", *fields)
        else:
            print(f"update {action[1]} -> {label['name']}")
            if not (args.dry_run or args.check):
                gh(
                    "-X", "PATCH", f"repos/{repo}/labels/{quote(action[1])}",
                    "-f", f"new_name={label['name']}", *fields,
                )
    missing = without_kind(pages(f"repos/{repo}/issues?state=open"), wanted)
    if missing:
        print("open issues without a kind label: " + ", ".join(f"#{n}" for n in missing))
    else:
        print("every open issue has a kind label")
    return 1 if args.check and (actions or missing) else 0


if __name__ == "__main__":
    sys.exit(main())
