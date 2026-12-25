"""GitHub REST client and a retrying HTTP helper (standard library only)."""
import json
import os
import time
import urllib.error
import urllib.request

RETRY = {429, 500, 502, 503, 504}


def send(req, timeout=60, attempts=4, sleep=time.sleep):
    for n in range(attempts):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as res:
                return res.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code not in RETRY or n == attempts - 1:
                print(f"HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:500]}")
                raise
        except urllib.error.URLError:
            if n == attempts - 1:
                raise
        sleep(2 ** n)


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
        # Only reads are retried, so a write is never repeated by accident.
        raw = send(req, attempts=4 if method == "GET" else 1)
        return json.loads(raw) if "json" in accept else raw

    def pages(self, path):
        items, page = [], 1
        while True:
            batch = self.call("GET", f"{path}?per_page=100&page={page}")
            items += batch
            if len(batch) < 100:
                return items
            page += 1
