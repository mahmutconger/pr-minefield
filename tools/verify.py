"""Prove the ground truth by running it.

For every PR: apply change.diff to a copy of base/, run the legacy test suite,
then run the proof. A mined PR must fail its proof and pass it once the fix is
applied. A clean PR must pass its proof.

Claims that reviewers filed under "other" have their own tests in proofs/claims.
Such a test passes when the claim is true.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run_tests(workdir: Path, target: str) -> tuple[int, int, list[dict]]:
    """Return (passed, failed, measurements).

    Only a failed assertion counts as a failure. A crash, such as a renamed
    import, proves nothing and stops the run.
    """
    log = workdir / "measurements.jsonl"
    log.unlink(missing_ok=True)
    env = {**os.environ, "PYTHONPATH": str(workdir), "MEASUREMENTS": str(log),
           "PYTHONDONTWRITEBYTECODE": "1"}
    report = workdir / "report.xml"
    subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
         f"--junitxml={report}", target],
        cwd=workdir, env=env, capture_output=True, text=True,
    )
    suite = ET.parse(report).getroot().find("testsuite")
    total, failed, errors = (int(suite.get(k)) for k in ("tests", "failures", "errors"))
    crashed = [f for f in suite.iter("failure")
               if not f.get("message", "").startswith(("AssertionError", "assert "))]
    if errors or crashed or not total:
        raise SystemExit(f"{target} did not run cleanly in {workdir}")
    lines = log.read_text().splitlines() if log.exists() else []
    return total - failed, failed, [json.loads(line) for line in lines]


def apply(workdir: Path, diff: Path) -> None:
    subprocess.run(["git", "apply", str(diff)], cwd=workdir, check=True)


def verify(answer: dict) -> dict:
    pr = answer["id"]
    expected = len(answer["defects"])
    with tempfile.TemporaryDirectory() as tmp:
        workdir = Path(tmp)
        shutil.copytree(ROOT / "base", workdir, dirs_exist_ok=True)
        shutil.copytree(ROOT / "proofs", workdir / "proofs")
        apply(workdir, ROOT / "prs" / pr / "change.diff")
        proof = f"proofs/test_{pr.replace('-', '_')}.py"
        _, legacy_failed, _ = run_tests(workdir, "tests")
        _, failed, before = run_tests(workdir, proof)
        result = {"pr": pr, "planted": expected, "legacy_suite_green": legacy_failed == 0,
                  "proof_failures": failed, "measured": before}
        ok = legacy_failed == 0 and failed == expected
        if expected:
            apply(workdir, ROOT / "answers" / f"{pr}.fix.diff")
            _, legacy_failed, _ = run_tests(workdir, "tests")
            _, failed, after = run_tests(workdir, proof)
            result["measured_after_fix"] = after
            ok = ok and legacy_failed == 0 and failed == 0
        result["ok"] = ok
        return result


def verify_claim(claim: dict) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        workdir = Path(tmp)
        shutil.copytree(ROOT / "base", workdir, dirs_exist_ok=True)
        shutil.copytree(ROOT / "proofs", workdir / "proofs")
        if claim["run_on"] == "pr":
            apply(workdir, ROOT / "prs" / claim["pr"] / "change.diff")
        _, failed, measured = run_tests(workdir, f"proofs/claims/{claim['proof']}.py")
        verdict = "refuted" if failed else "confirmed"
        ok = verdict == claim["verdict"]
        if claim.get("gone_after_fix"):
            apply(workdir, ROOT / "answers" / f"{claim['pr']}.fix.diff")
            _, failed, after = run_tests(workdir, f"proofs/claims/{claim['proof']}.py")
            measured += [{f"{name} (after fix)": value} for m in after for name, value in m.items()]
            ok = ok and failed > 0
        return {**claim, "measured": measured, "ok": ok}


def main() -> int:
    answers = [json.loads(p.read_text()) for p in sorted((ROOT / "answers").glob("pr-*.json"))]
    claims = json.loads((ROOT / "answers" / "other-claims.json").read_text())
    with ThreadPoolExecutor(os.cpu_count()) as pool:
        claim_results = pool.map(verify_claim, claims)
        results = list(pool.map(verify, answers))
        claim_results = list(claim_results)
    for r in results:
        kind = f"{r['planted']} mine(s)" if r["planted"] else "clean"
        print(f"{'OK ' if r['ok'] else 'BAD'} {r['pr']}  {kind}")
        fixed = r.get("measured_after_fix", [])
        for i, item in enumerate(r["measured"]):
            for name, value in item.items():
                tail = f"  -> after fix: {fixed[i][name]}" if fixed else ""
                print(f"      {name}: {value}{tail}")
    for c in claim_results:
        print(f"{'OK ' if c['ok'] else 'BAD'} {c['pr']}  claim {c['verdict']}: {c['proof']}")
        for item in c["measured"]:
            for name, value in item.items():
                print(f"      {name}: {value}")
    out = ROOT / "results" / "verification.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps({"prs": results, "claims": claim_results}, indent=2, ensure_ascii=False) + "\n")
    return 0 if all(r["ok"] for r in results + claim_results) else 1


if __name__ == "__main__":
    sys.exit(main())
