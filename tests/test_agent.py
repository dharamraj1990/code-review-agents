import io
import json
import unittest
import urllib.error
from unittest import mock

from agent.github import send
from agent.merge import merge
from agent.publish import publish
from agent.review import analyze

DIFF = "diff --git a/app/x.py b/app/x.py\n+x = 1\n"


class FakeGitHub:
    def __init__(self, diff=DIFF, files=("app/x.py",), tests="success"):
        self.diff, self.files, self.tests = diff, files, tests
        self.statuses, self.comments, self.merged = [], [], False

    def pages(self, path):
        return [{"filename": f} for f in self.files]

    def call(self, method, path, body=None, accept="json"):
        if "diff" in accept:
            return self.diff
        if method == "PUT":
            self.merged = True
        elif method == "POST" and path.startswith("/statuses/"):
            self.statuses.insert(0, {**body, "creator": {"login": "github-actions[bot]"}})
        elif method == "POST":
            self.comments.append(body["body"])
        elif "/statuses" in path:
            return self.statuses
        elif "/check-runs" in path:
            return {"check_runs": [{"conclusion": self.tests}]}
        else:
            return {"state": "open", "draft": False, "base": {"ref": "main"},
                    "head": {"sha": "abc"}, "changed_files": len(self.files)}
        return {}


def model(*findings):
    return lambda _: json.dumps({"findings": list(findings)})


def finding(severity, message="m"):
    return {"severity": severity, "file": "app/x.py", "line": 1, "message": message}


def run(gh, reply):
    return publish(gh, 1, "abc", json.dumps(analyze(gh, 1, "abc", reply)))


class AgentTest(unittest.TestCase):
    def test_minor_findings_can_merge(self):
        gh = FakeGitHub()
        self.assertTrue(run(gh, model(finding("minor"))))
        self.assertTrue(merge(gh, 1, "abc"))

    def test_major_finding_blocks(self):
        gh = FakeGitHub()
        self.assertFalse(run(gh, model(finding("major"))))
        self.assertFalse(merge(gh, 1, "abc"))

    def test_secret_never_reaches_model(self):
        gh = FakeGitHub(diff="+key = 'sk-" + "a" * 30 + "'\n")
        spy = mock.Mock()
        self.assertFalse(run(gh, spy))
        spy.assert_not_called()

    def test_failed_analysis_fails_closed(self):
        gh = FakeGitHub()
        self.assertFalse(publish(gh, 1, "abc", ""))
        self.assertFalse(merge(gh, 1, "abc"))

    def test_model_output_is_defused(self):
        gh = FakeGitHub()
        run(gh, model(finding("minor", "@admin see http://evil <img>")))
        for bad in ("@admin", "http://", "<img"):
            self.assertNotIn(bad, gh.comments[0])

    def test_other_gates(self):
        for gh, sha in [(FakeGitHub(tests="failure"), "abc"),
                        (FakeGitHub(files=("agent/merge.py",)), "abc"),
                        (FakeGitHub(), "old")]:
            run(gh, model())
            self.assertFalse(merge(gh, 1, sha))
            self.assertFalse(gh.merged)

    def test_retry_then_success(self):
        err = urllib.error.HTTPError("u", 429, "slow", {}, io.BytesIO(b""))
        with mock.patch("urllib.request.urlopen", side_effect=[err, io.BytesIO(b"ok")]):
            self.assertEqual(send("req", sleep=lambda _: None), "ok")
