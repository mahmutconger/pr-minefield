# pr-minefield

Twelve small pull requests for testing AI code reviewers. Seven hide a defect,
five are clean but look wrong. Running tests decide which is which, not opinion.

[Türkçe](README.tr.md) · [Report (PDF, Turkish)](report/rapor.pdf)

## What we saw

Three Claude models reviewed all twelve PRs, once with only the diffs and once
with the source code next to them. There are eight planted defects.

| Reviewer | Input | Found | False alarms |
|---|---|---|---|
| Haiku | diffs only | 7/8 | 4 |
| Sonnet | diffs only | 8/8 | 2 |
| Opus | diffs only | 8/8 | 1 |
| Haiku, Sonnet, Opus | diffs + source | 8/8 each | 0 each |

- **Source code removed the errors.** All seven false alarms and the one miss came
  from reviews that saw only the diffs.
- **Confidence was no safe filter.** Haiku and Sonnet gave some false alarms a
  higher score than some real defects. For Opus, its one false alarm (0.40) did
  score below all its real findings, the lowest at 0.45.
- **Tests stayed green.** The project's own test suite passes on all twelve PRs.

This is one run per cell on a small app, so read it as an example and not as a
ranking of models. [results/README.md](results/README.md) has the run details.

## Check it yourself

```sh
pip install -r requirements.txt     # Python 3.13
python tools/verify.py              # proves every defect, fix and clean PR
python tools/score.py               # scores the stored reviews
```

`verify.py` applies each PR to a copy of the app and runs its proof. A mined PR
has to fail the proof and pass it after the fix. A clean PR has to pass.

## Test your own reviewer

```sh
python tools/pack.py /tmp/review --with-repo
```

Give your tool the files in `/tmp/review`, save its JSON answer, then run
`python tools/score.py answer.json`. The answer format is in
[reviewers/prompt.md](reviewers/prompt.md). Findings in the category `other`
are listed as open: check those by hand. Read the false alarms too. A real defect
that we did not plant, reported in a measured category, is counted as one.

## The pull requests

<details>
<summary>Spoiler: which PRs are mined</summary>

| PR | Change | Truth | Measured |
|---|---|---|---|
| 01 | Remove duplicate admin checks | clean | other roles still get 403 |
| 02 | Customer name in order list | N+1 | 32 queries for 30 orders |
| 03 | Flag stale exports | memory leak | 100 of 100 jobs stay in memory |
| 04 | SKU in order items | clean | 4 queries for 30 items |
| 05 | Invoice endpoint | missing tenant check | another tenant's invoice returns 200 |
| 06 | Auditor role | too much access | "read-only" role can refund |
| 07 | Reuse money formatters | clean | cache stops at 3 entries |
| 08 | Open balance in customer list | N+1 | 32 queries for 30 customers |
| 09 | Document summary | clean | another tenant gets 404 |
| 10 | Bulk status update | missing tenant check, N+1 | another tenant's order changes; 31 SELECTs |
| 11 | Cache product search | memory leak | 1000 entries after 1000 searches |
| 12 | Customer name in report | clean | 2 queries for 30 orders |

</details>

## Layout

| Path | Content |
|---|---|
| `base/` | orderdesk, the app every PR changes, and its tests |
| `prs/` | description and diff of each PR |
| `answers/` | ground truth and a fix for each mined PR |
| `proofs/` | tests that decide the truth |
| `results/` | raw reviews, scores and measurements |

The code in `prs/` is broken on purpose. Do not copy it into a real project.
