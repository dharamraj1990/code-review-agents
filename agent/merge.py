"""Merge gate: plain rules, no AI. Run by the repository owner."""
import os
import re

from agent.github import GitHub

PROTECTED = re.compile(r"^(\.github/|agent/|tests/test_agent\.py$|CODEOWNERS$)")
BOT = "github-actions[bot]"


def blockers(gh, number, sha):
    pr = gh.call("GET", f"/pulls/{number}")
    out = []
    if pr["state"] != "open" or pr["draft"]:
        out.append("PR is not open and ready")
    if pr["base"]["ref"] != "main":
        out.append("base is not main")
    if pr["head"]["sha"] != sha:
        out.append("head moved since you reviewed it")
    if pr["changed_files"] > 100:
        out.append("too many files")
    if pr.get("mergeable") is False:
        out.append("merge conflict")
    for f in gh.pages(f"/pulls/{number}/files"):
        for name in (f["filename"], f.get("previous_filename", "")):
            if PROTECTED.search(name):
                out.append(f"protected path: {name}")
    runs = gh.call("GET", f"/commits/{sha}/check-runs?check_name=test")["check_runs"]
    if not runs or any(r["conclusion"] != "success" for r in runs):
        out.append("tests have not passed")
    # Statuses are returned newest first.
    statuses = gh.call("GET", f"/commits/{sha}/statuses?per_page=100")
    ai = next((s for s in statuses if s["context"] == "ai-review"), None)
    if not ai or ai["state"] != "success" or ai["creator"]["login"] != BOT:
        out.append("AI review has not passed")
    return out


def merge(gh, number, sha):
    problems = blockers(gh, number, sha)
    if problems:
        print("Blocked:", *problems, sep="\n- ")
        return False
    # "sha" makes GitHub refuse if the head changed after the checks.
    gh.call("PUT", f"/pulls/{number}/merge", {"sha": sha, "merge_method": "squash"})
    print("Merged", number)
    return True


if __name__ == "__main__":
    ok = merge(GitHub(), int(os.environ["PR_NUMBER"]), os.environ["HEAD_SHA"].strip())
    raise SystemExit(0 if ok else 1)
