"""Small secret detector. It is a backstop, not a full scanner."""
import re
import subprocess

PATTERN = re.compile(
    r"sk-[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{40,}"
    r"|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----"
)


def main():
    files = subprocess.check_output(["git", "ls-files", "-z"], text=True).split("\0")
    bad = []
    for name in filter(None, files):
        with open(name, encoding="utf-8", errors="ignore") as f:
            bad += [f"{name}:{n}" for n, line in enumerate(f, 1) if PATTERN.search(line)]
    print("\n".join(["Possible secrets (values hidden):", *bad]) if bad else "No secrets found")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
