"""Stage 2 (publish): post the verdict. Has write access but no model key."""
import json
import os

from agent.github import GitHub


def safe(text):
    """Defuse mentions, HTML, links and line breaks in model output."""
    return (" ".join(text.split()).replace("@", "@\u200b").replace("<", "&lt;")
            .replace("[", "\\[").replace("://", ":\u200b//"))


def publish(gh, number, sha, raw):
    def status(state, note):
        gh.call("POST", f"/statuses/{sha}",
                {"state": state, "context": "ai-review", "description": note})

    if not raw:
        status("error", "review did not complete")
        return False
    findings = json.loads(raw)
    blocking = sum(f["severity"] != "minor" for f in findings)
    lines = [f"### AI review of `{sha}`", ""] + ([
        f"- **{f['severity']}** {safe(f['file'])}:{f['line']}: {safe(f['message'])}"
        for f in findings] or ["No findings."])
    gh.call("POST", f"/issues/{number}/comments", {"body": "\n".join(lines)})
    status("failure" if blocking else "success", f"{blocking} blocking finding(s)")
    return not blocking


if __name__ == "__main__":
    ok = publish(GitHub(), int(os.environ["PR_NUMBER"]), os.environ["HEAD_SHA"],
                 os.environ.get("FINDINGS", ""))
    raise SystemExit(0 if ok else 1)
