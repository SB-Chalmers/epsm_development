"""Check the shared label file and the label plan, without network access."""

from __future__ import annotations

import doctest
import unittest

from scripts import sync_labels


class SharedLabels(unittest.TestCase):
    """The label file is valid and the plan never removes labels."""

    def test_label_file_is_complete(self):
        labels = sync_labels.load_labels()
        for label in labels:
            self.assertEqual(set(label), {"name", "color", "description", "group"})
            self.assertRegex(label["color"], r"^[0-9A-Fa-f]{6}$")
            self.assertIn(label["group"], {"kind", "area", "status", "triage"})
        kinds = {label["name"] for label in labels if label["group"] == "kind"}
        self.assertTrue({"bug", "enhancement", "documentation", "roadmap"} <= kinds)

    def test_plan_creates_missing_and_corrects_changed_labels(self):
        existing = [
            {"name": "Bug", "color": "000000", "description": "old"},
            {"name": "area: weather", "color": "1D76DB", "description": "Local area"},
        ]
        wanted = [
            {"name": "bug", "color": "d73a4a", "description": "Broken"},
            {"name": "roadmap", "color": "5319E7", "description": "Tracking"},
        ]
        actions = sync_labels.plan(existing, wanted)
        self.assertEqual([a[0] for a in actions], ["update", "create"])
        self.assertEqual(actions[0][1], "Bug")

    def test_plan_is_empty_when_labels_match(self):
        labels = sync_labels.load_labels()
        existing = [dict(label) for label in labels]
        self.assertEqual(sync_labels.plan(existing, labels), [])

    def test_docstring_examples(self):
        failures, _ = doctest.testmod(sync_labels)
        self.assertEqual(failures, 0)


if __name__ == "__main__":
    unittest.main()
