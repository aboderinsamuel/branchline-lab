import json
import unittest
from pathlib import Path
from build import render

class Dashboard(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(Path("status.json").read_text(encoding="utf-8-sig"))
        self.sha = "a"*40

    def test_current_update(self):
        self.assertIn("release="+self.sha, render(self.data, self.sha))

    def test_allowed_states(self):
        for state in ("online", "maintenance", "outage"):
            self.assertIn(">"+state+"</strong>", render(dict(self.data,status=state), self.sha))

    def test_typo_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Invalid status"):
            render(dict(self.data,status="onlne"), self.sha)

    def test_blank_message_is_rejected(self):
        with self.assertRaises(ValueError):
            render(dict(self.data,message=" "), self.sha)

    def test_missing_field_is_rejected(self):
        with self.assertRaises(ValueError):
            render({}, self.sha)

    def test_message_is_plain_text(self):
        self.assertIn("&lt;test&gt;", render(dict(self.data,message="<test>"), self.sha))
