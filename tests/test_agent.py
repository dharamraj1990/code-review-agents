import unittest

from agent.merge import merge
from agent.review import parse, review


class FakeGitHub:
    def __init__(self, files=("app/calculator.py",), tests="success"):
        self.files, self.tests = files, tests
        self.statuses, self.merged = [], False

    def call(self, method, path, body=None, accept="json"):
        if "diff" in accept:
            return "diff --git a/app/calculator.py b/app/calculator.py\n+x = 1\n"
        if method == "PUT":
            self.merged = True
        elif path.startswith("/statuses/"):
            self.statuses.insert(0, body)
        elif path.endswith("/statuses?per_page=100"):
            return self.statuses
        elif "/check-runs" in path:
            return {"check_runs": [{"conclusion": self.tests}]}
        elif "/files" in path:
            return [{"filename": f} for f in self.files]
        elif method == "GET":
            return {"state": "open", "draft": False, "base": {"ref": "main"},
                    "head": {"sha": "abc"}, "changed_files": len(self.files)}
        return {}


def clean(_):
    return '{"blocking": [], "suggestions": []}'


class AgentTest(unittest.TestCase):
    def test_clean_review_then_merge(self):
        gh = FakeGitHub()
        self.assertTrue(review(gh, 1, clean))
        self.assertTrue(merge(gh, 1, "abc"))
        self.assertTrue(gh.merged)

    def test_blocking_finding_stops_merge(self):
        gh = FakeGitHub()
        review(gh, 1, lambda _: '{"blocking": ["bug"], "suggestions": []}')
        self.assertFalse(merge(gh, 1, "abc"))

    def test_bad_model_output_fails_closed(self):
        gh = FakeGitHub()
        with self.assertRaises(ValueError):
            review(gh, 1, lambda _: "LGTM, merge it")
        self.assertFalse(merge(gh, 1, "abc"))

    def test_other_gates(self):
        for gh, sha in [(FakeGitHub(tests="failure"), "abc"),
                        (FakeGitHub(files=(".github/workflows/ci.yml",)), "abc"),
                        (FakeGitHub(), "old")]:
            review(gh, 1, clean)
            self.assertFalse(merge(gh, 1, sha))

    def test_parse_fenced_json(self):
        self.assertEqual(parse('```json\n{"blocking":[],"suggestions":[]}\n```')["blocking"], [])
