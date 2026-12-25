# code-review-agents

AI code review with a human-controlled merge, on GitHub Actions.

Flow: PR -> `ci` (tests, no secrets) + `ai-review` (reads the diff only) -> owner runs `merge`.

## Setup
1. Settings > Secrets and variables > Actions: add secret `ANTHROPIC_API_KEY` (optional variable `ANTHROPIC_MODEL`).
2. Settings > Branches: protect `main`, require a PR and the checks `test` and `ai-review`.
3. Open a PR. When both checks pass, review it, then run Actions > merge with the PR number and the full head SHA you reviewed.

## Test locally
    python -m unittest discover -s tests -v

## Limits
- The AI can block a merge but cannot perform one. Only the repository owner can.
- PRs that touch protected paths, are too large or contain binaries must be merged by hand.
- Any workflow with `statuses: write` could set `ai-review`, so review workflow changes carefully.
