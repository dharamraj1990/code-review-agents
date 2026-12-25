"""Minimal GitHub REST client (standard library only)."""
import json
import os
import urllib.request


class GitHub:
    def __init__(self, repo=None, token=None):
        self.base = f"https://api.github.com/repos/{repo or os.environ['GITHUB_REPOSITORY']}"
        self.token = token or os.environ["GITHUB_TOKEN"]

    def call(self, method, path, body=None, accept="application/vnd.github+json"):
        req = urllib.request.Request(
            self.base + path,
            method=method,
            data=json.dumps(body).encode() if body is not None else None,
            headers={"Authorization": f"Bearer {self.token}", "Accept": accept},
        )
        with urllib.request.urlopen(req, timeout=60) as res:
            raw = res.read().decode("utf-8", "replace")
        return json.loads(raw) if "json" in accept else raw
