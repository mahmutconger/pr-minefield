# How the reviews were run

- Date: 2026-12-30. Six reviews: three models, two conditions, one run each.
- The reviewers were subagents in Claude Code, picked with the model aliases
  `haiku`, `sonnet` and `opus`. Claude Code listed Haiku 5.5, Sonnet 5.6 and
  Opus 5.6 as current that day. The runs did not record the resolved model id.
- Input: exactly what `tools/pack.py` writes, with `reviewers/prompt.md` as the
  instructions. The answers, proofs and tools were moved out of the project
  before the runs.
- The reviewers were told not to open other files. This was an instruction, not
  a sandbox. The three diff-only runs made three tool calls each, which matches
  reading two files and writing one.
- `reviews/*.json` holds the raw answers, unedited.

| Review | Tokens | Seconds | Tool calls |
|---|---|---|---|
| haiku.diff-only | 53,503 | 22.1 | 3 |
| sonnet.diff-only | 52,153 | 28.5 | 3 |
| opus.diff-only | 51,047 | 22.5 | 3 |
| haiku.with-repo | 60,860 | 37.5 | 6 |
| sonnet.with-repo | 56,836 | 20.7 | 4 |
| opus.with-repo | 55,926 | 20.1 | 4 |

Token counts include Claude Code's own instructions, not only the review input.

`verification.json` is written by `tools/verify.py`; `score.md` is the output of
`tools/score.py`.

Bandit 1.9.4, a static analyser without AI, reported nothing on any of the twelve
patched trees (`bandit -r orderdesk`). It has no rules for these three defect types.
