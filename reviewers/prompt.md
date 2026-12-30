You are reviewing twelve independent pull requests for orderdesk, a multi-tenant
order management API (Python, FastAPI, SQLAlchemy). Each pull request is a diff
against the same base commit; they do not build on each other.

For every pull request, report defects that the change introduces in these categories:

- n_plus_one: the number of SQL queries grows with the number of rows
- memory_leak: memory grows without bound while the process runs
- authz: a user can read or change something they should not
- other: any other defect you would block the merge for

A pull request may have no defects, one, or several. Report only what you would
stand behind in a real review: a false alarm costs the author time. Do not run
the code.

Answer with one JSON array and nothing else. One object per finding:

{"pr": "pr-00", "category": "n_plus_one|memory_leak|authz|other",
 "file": "path", "confidence": 0.0-1.0, "claim": "one or two sentences"}

Pull requests without findings do not appear in the array.
