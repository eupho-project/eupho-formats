"""Verify that reader-facing pages, examples and canonical files stay in sync."""

import json
import re
import unittest

from test_acf import ROOT, SCHEMA, loads


class Publication(unittest.TestCase):
    def test_relative_links_and_titles(self):
        for page in [ROOT / "README.md", *(ROOT / "docs").rglob("*.md")]:
            body = page.read_text(encoding="utf-8")
            self.assertTrue(body.startswith("# "), page)
            for href in re.findall(r"\]\(([^)\s]+)\)", body):
                if href.startswith("https://"):
                    continue
                target = (page.parent / href.split("#")[0]).resolve()
                self.assertTrue(
                    target.is_relative_to(ROOT) and target.is_file(), (page, href)
                )

    def test_canonical_schema_and_example(self):
        path = ROOT / "schemas/ai-conversation/v1/turn.schema.json"
        self.assertEqual(SCHEMA, json.loads(path.read_bytes()))
        intro = ROOT / "docs/ai-conversation/README.md"
        code = intro.read_text(encoding="utf8").split("```json\n")[1].split("```")[0]
        self.assertEqual(loads(code.encode())["turn"]["status"], "interrupted")
