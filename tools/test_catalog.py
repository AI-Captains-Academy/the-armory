"""Tests for tools/catalog.py. Run: python3 tools/test_catalog.py"""

import copy
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import catalog  # noqa: E402

OWN = {
    "id": "sample-rig", "name": "Sample", "repo": "https://github.com/example/sample-rig", "group": "ai-captains",
    "made_by": None, "upstream": None, "job": "content", "does": "Writes posts | threads", "for": "Solo founders",
    "audiences": ["owner"], "setup": "easy", "needs": ["Claude Code"],
    "quick_start": ["git clone https://github.com/example/sample-rig", "cd sample-rig", "claude"], "license": "MIT",
}
COMMUNITY = dict(OWN, id="other-rig", name="Other", repo="https://github.com/example/other-rig", group="community",
                 made_by="someone", upstream="https://github.com/someone/other-rig", setup="hard", license=None)
README = "# Title\n\nIntro.\n\n" + catalog.START + "\nold\n" + catalog.END + "\n\n## After\n\nKept.\n"


def data(*rigs):
    return {"rigs": [copy.deepcopy(r) for r in rigs]}


class Validate(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(len(catalog.validate(data(OWN, COMMUNITY))), 2)

    def bad(self, change, rig=OWN):
        r = copy.deepcopy(rig)
        change(r)
        with self.assertRaises(catalog.Invalid):
            catalog.validate({"rigs": [r]})

    def test_missing_and_unknown_keys(self):
        self.bad(lambda r: r.pop("does"))
        self.bad(lambda r: r.update(price="10"))

    def test_duplicate_id(self):
        with self.assertRaises(catalog.Invalid):
            catalog.validate(data(OWN, OWN))

    def test_enums(self):
        self.bad(lambda r: r.update(group="partner"))
        self.bad(lambda r: r.update(job="cooking"))
        self.bad(lambda r: r.update(setup="trivial"))
        self.bad(lambda r: r.update(audiences=["owner", "investor"]))
        self.bad(lambda r: r.update(audiences=[]))

    def test_links(self):
        self.bad(lambda r: r.update(repo="http://example.com/x"))
        self.bad(lambda r: r.update(upstream=None), COMMUNITY)
        self.bad(lambda r: r.update(made_by=""), COMMUNITY)
        self.bad(lambda r: r.update(made_by="someone"))

    def test_lists(self):
        self.bad(lambda r: r.update(needs=[]))
        self.bad(lambda r: r.update(quick_start=["ok", ""]))

    def test_lengths_and_money(self):
        self.bad(lambda r: r.update(does="x" * 91))
        self.bad(lambda r: r.update(**{"for": "x" * 61}))
        self.bad(lambda r: r.update(does="Saves $500 a month"))
        self.bad(lambda r: r.update(**{"for": "Anyone who wants a discount"}))

    def test_shape(self):
        for bad in ([], {"rigs": {}}, {"rigs": [], "extra": 1}):
            with self.assertRaises(catalog.Invalid):
                catalog.validate(bad)


class Render(unittest.TestCase):
    def test_tables(self):
        out = catalog.tables([OWN, COMMUNITY])
        self.assertTrue(out.startswith(catalog.START) and out.endswith(catalog.END))
        self.assertIn("| [Sample](https://github.com/example/sample-rig) | Writes posts \\| threads | Solo founders | Easy |",
                      out)
        self.assertIn("[someone](https://github.com/someone/other-rig) | Harder |", out)
        self.assertLess(out.index("### AI Captains Rigs"), out.index("### Community Picks"))

    def test_no_community_section_when_none(self):
        self.assertNotIn("Community Picks", catalog.tables([OWN]))

    def test_rebuild_keeps_hand_text(self):
        out = catalog.rebuild(README, [OWN])
        self.assertTrue(out.startswith("# Title\n\nIntro.\n\n"))
        self.assertTrue(out.endswith("\n\n## After\n\nKept.\n"))
        self.assertNotIn("\nold\n", out)
        self.assertEqual(catalog.rebuild(out, [OWN]), out)

    def test_markers_required_once(self):
        for text in ("no markers", README + catalog.START):
            with self.assertRaises(catalog.Invalid):
                catalog.rebuild(text, [OWN])


class ThisRepo(unittest.TestCase):
    def test_rigs_json_valid_and_readme_current(self):
        rigs = catalog.validate(catalog.load())
        with open(catalog.README, encoding="utf-8") as f:
            text = f.read()
        self.assertEqual(catalog.rebuild(text, rigs), text, "run python3 tools/catalog.py --write")

    def test_rigs_json_is_plain_json(self):
        with open(catalog.RIGS, encoding="utf-8") as f:
            json.load(f)


if __name__ == "__main__":
    unittest.main()
