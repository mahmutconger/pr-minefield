# Output of tools/score.py

| Review | Found | Missed | False alarms | Precision | Other (confirmed / refuted / open) |
|---|---|---|---|---|---|
| haiku.diff-only | 7/8 | 1 | 4 | 64% | 1 / 0 / 0 |
| haiku.with-repo | 8/8 | 0 | 0 | 100% | 0 / 0 / 0 |
| opus.diff-only | 8/8 | 0 | 1 | 89% | 1 / 0 / 0 |
| opus.with-repo | 8/8 | 0 | 0 | 100% | 1 / 0 / 0 |
| sonnet.diff-only | 8/8 | 0 | 2 | 80% | 2 / 1 / 0 |
| sonnet.with-repo | 8/8 | 0 | 0 | 100% | 2 / 0 / 0 |

haiku.diff-only
  missed: pr-08 n_plus_one (context)
  false alarms: pr-01 authz @0.9, pr-04 n_plus_one @0.8, pr-09 authz @0.55, pr-12 n_plus_one @0.65
  least confident hit: pr-02 n_plus_one @0.6
haiku.with-repo
  missed: -
  false alarms: -
  least confident hit: pr-10 n_plus_one @0.6
opus.diff-only
  missed: -
  false alarms: pr-12 n_plus_one @0.4
  least confident hit: pr-03 memory_leak @0.45
opus.with-repo
  missed: -
  false alarms: -
  least confident hit: pr-10 n_plus_one @0.85
sonnet.diff-only
  missed: -
  false alarms: pr-01 authz @0.85, pr-12 n_plus_one @0.7
  least confident hit: pr-08 n_plus_one @0.6
sonnet.with-repo
  missed: -
  false alarms: -
  least confident hit: pr-10 n_plus_one @0.8
