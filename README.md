# code-review-agents

AI code review with an owner-controlled merge on GitHub Actions.

    PR -> ci (secret scan, lint, tests)
       -> analyze (model key, read-only) -> publish (write, no model key)
       -> owner reviews -> merge (rules only, no AI)

## Setup
1. Actions secret `OPENAI_API_KEY`; optional variable `OPENAI_MODEL` (default `gpt-6-luna`).
2. Ruleset on `main`: require a PR, require checks `test` and `ai-review`, block force pushes.
3. Settings > Advanced Security: enable secret scanning, push protection and CodeQL default setup.
4. Set a spend limit on the OpenAI project.

## Operate
- Merge: Actions > merge, with the PR number and the full head SHA you reviewed.
- Blockers and majors fail the review. Minor findings do not.
- `agent/`, `.github/` and `tests/test_agent.py` changes are merged by hand.
- Kill switch: disable the `ai-review-run` and `merge` workflows, then revoke the key.

## Local checks
    python3 -m agent.secrets_scan && python3 -m unittest discover -s tests -v
