#!/usr/bin/env python3
"""Local workflow, source inverse and real filesystem regression; no native admission."""
import argparse
import ast
import contextlib
import copy
import hashlib
import io
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import types

ROOT = Path(__file__).resolve().parent
CHECKS = []
HEAD, RUN, ATTEMPT = "a" * 40, "123", "1"


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def check(name, callback, category="local"):
    callback()
    CHECKS.append({"name": name, "category": category, "status": "PASS"})


def same(a, b):
    assert a == b, (a, b)


def rejects(callback, expected=None):
    try:
        callback()
    except (ValueError, AssertionError, OSError) as error:
        if expected is not None:
            assert expected in str(error), (expected, str(error))
        return
    raise AssertionError("expected actual rejection")


def replay(path):
    q = json.loads(path.read_bytes())
    before, after = [q[k]["whole_utf8"].encode() for k in ("before", "after")]
    assert pin(before) == {k: q["before"][k] for k in ("bytes", "sha256")}
    assert pin(after) == {k: q["after"][k] for k in ("bytes", "sha256")}
    value = before
    for edit in q["edits"]:
        at, old, new = edit["offset"], edit["removed"].encode(), edit["inserted"].encode()
        assert pin(value) == edit["before"] and value[at:at + len(old)] == old
        value = value[:at] + new + value[at + len(old):]
        assert pin(value) == edit["after"]
    assert value == after
    for edit in reversed(q["edits"]):
        at, old, new = edit["offset"], edit["removed"].encode(), edit["inserted"].encode()
        assert pin(value) == edit["after"] and value[at:at + len(new)] == new
        value = value[:at] + old + value[at + len(new):]
        assert pin(value) == edit["before"]
    assert value == before
    return q


def module(path, name):
    m = types.ModuleType(name)
    m.__file__ = str(path)
    exec(compile(path.read_bytes(), str(path), "exec", dont_inherit=True, optimize=0), m.__dict__)
    return m


def functions(path):
    text = path.read_text()
    return {n.name: ast.get_source_segment(text, n) for n in ast.parse(text).body if isinstance(n, ast.FunctionDef)}


def condition(expression, outcomes, cancelled=False):
    assert expression.startswith("${{ ") and expression.endswith(" }}")
    terms = expression[4:-3].strip().split(" && ")
    result = True
    for term in terms:
        if term == "!cancelled()":
            result = result and not cancelled
        elif term == "always()":
            pass
        else:
            match = re.fullmatch(r"steps\.([a-z0-9-]+)\.outcome == 'success'", term)
            assert match, term
            result = result and outcomes.get(match.group(1)) == "success"
    return result


def workflow_checks():
    old = json.loads((ROOT / "inputs/current110-reference.before.yml").read_bytes())
    native = json.loads((ROOT / "inputs/current110-native.before.yml").read_bytes())
    new = json.loads((ROOT / "production/current110-reference.yml").read_bytes())
    a, b = old["jobs"]["reference-environment"], new["jobs"]["reference-environment"]
    old_by_name = {s["name"]: s for s in a["steps"]}
    by_name = {s["name"]: s for s in b["steps"]}
    by_id = {s["id"]: s for s in b["steps"] if "id" in s}
    check("whole job 180min, original read-only permission and runner", lambda: same(
        (b["timeout-minutes"], new["permissions"], b["runs-on"]), (180, old["permissions"], a["runs-on"])))
    for name, original in old_by_name.items():
        if name in (a["steps"][0]["name"], a["steps"][1]["name"], a["steps"][2]["name"]):
            continue
        check("entire original reference step: " + name, lambda name=name, original=original: same(by_name[name], original), "whole-source")
    current_sparse = set(by_id["checkout"]["with"]["sparse-checkout"].splitlines())
    for source in (a["steps"], native["jobs"]["cold-build"]["steps"]):
        checkout = next(s for s in source if s.get("uses", "").startswith("actions/checkout@"))
        check("complete sparse dependency subset " + str(len(checkout["with"]["sparse-checkout"].splitlines())),
              lambda checkout=checkout: same(set(checkout["with"]["sparse-checkout"].splitlines()) <= current_sparse, True))
    includes = re.findall(r"^include (.+)$", (ROOT / "inputs/Makefile.before").read_text(), re.M)
    check("all ten Makefile includes in exact sparse closure", lambda: same(
        (len(includes), all("/" + name in current_sparse for name in includes)), (10, True)))
    original_commands = json.loads((ROOT / "ORIGINAL_NATIVE_CORE_COMMANDS.json").read_bytes())["steps"]
    for row in original_commands:
        step = by_id[row["id"]]
        check("original native command and timeout " + row["id"], lambda step=step, row=row: same(
            (step["run"], step.get("timeout-minutes")),
            (row["source_step"]["run"], row["source_step"].get("timeout-minutes"))), "whole-source")
    check("no API copy fixed SGD3043 or publisher execution", lambda: same(
        set(by_id) & {"api112", "copy112", "fixed208", "sgd", "sgd164", "full3043", "publish-source"}, set()))
    outcomes = {name: "success" for name in by_id}
    for bad in ("pipeline", "references", "reference-regression", "prefix-regression", "python-build-dependencies"):
        state = {**outcomes, bad: "failure"}
        for name in ("restore", "native-syntax", "source", "toolchain", "native", "machine"):
            check("native diagnostic independent of " + bad + ": " + name,
                  lambda name=name, state=state: same(condition(by_id[name]["if"], state), True))
    for bad in ("references", "machine", "reference-regression", "native975-regression"):
        for outcome in ("failure", "skipped", "cancelled"):
            check("native975 denied " + bad + " " + outcome, lambda bad=bad, outcome=outcome: same(
                condition(by_id["native975"]["if"], {**outcomes, bad: outcome}), False))
    check("native975 may run only with all required stages successful", lambda: same(condition(by_id["native975"]["if"], outcomes), True))
    check("native975 denied cancellation", lambda: same(condition(by_id["native975"]["if"], outcomes, True), False))
    artifacts = [s for s in b["steps"] if s.get("uses", "").startswith("actions/upload-artifact@")]
    check("two distinct always artifacts", lambda: same(
        (len(artifacts), len({s["with"]["path"] for s in artifacts}), [s["if"] for s in artifacts]),
        (2, 2, ["${{ always() }}", "${{ always() }}"])))
    for i, step in enumerate(b["steps"]):
        if "run" in step:
            check("complete Bash syntax step " + str(i), lambda step=step: subprocess.run(
                ["bash", "-n"], input=step["run"].encode(), check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE), "syntax")
    return new


def filesystem_checks(M, work):
    counter = 0
    def fixture():
        nonlocal counter
        counter += 1
        parent = work / ("case-%03d" % counter)
        parent.mkdir()
        root = parent / ("heptatorch-current110-" + RUN + "-" + ATTEMPT)
        evidence = parent / ("heptatorch-native975-evidence-" + RUN + "-" + ATTEMPT)
        root.mkdir()
        for name, status in M.REQUIRED_REPORTS.items():
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(enc({"status": status, "head": HEAD, "run_id": RUN, "attempt": ATTEMPT,
                                  "cases": 975, "calls": 975, "error_calls": 0,
                                  "exact_u64": 18446744073709551615, "fixture_only": True}))
        for i in range(64):
            path = root / ("native/result/cold/units/unit%02d.o" % i)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(bytes(range(256)) + str(i).encode())
        (root / "native/result/cold/heptatorch").write_bytes(b"\x7fELF\0\xff" * 32768)
        (root / "native975/actual-numerical/stderr").write_bytes(b"")
        (root / "restored/source.hepta").write_bytes(b"function body\n")
        return root, evidence
    def run(root, evidence):
        text = io.StringIO()
        with contextlib.redirect_stdout(text):
            result = M.collect(root, evidence, HEAD, RUN, ATTEMPT)
        report = json.loads((evidence / "READBACK.json").read_bytes())
        return result, report, text.getvalue()
    root, evidence = fixture()
    before = {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*") if p.is_file()}
    result, report, stdout = run(root, evidence)
    check("real complete binary/source/64object fixture capture", lambda: same((result, report["status"], len(report["complete_files"])),
          (0, "COMPLETE_CAPTURE", len(before))), "physical-read")
    for name, raw in before.items():
        assert (evidence / "native-root" / name).read_bytes() == raw
        assert {k: report["complete_files"][name][k] for k in ("bytes", "sha256")} == pin(raw)
    check("every original byte and exact u64 retained, no reserialization", lambda: same(
        (evidence / "native-root/native975/REPORT.json").read_bytes(), before["native975/REPORT.json"]), "physical-read")
    check("all source and copy nine-field versions captured", lambda: same(all(
        len(r["original_version"]) == len(r["artifact_version"]) == 9 and r["complete_copy_readback"]
        for r in report["complete_files"].values()), True))
    check("complete source final inventory/hash reread", lambda: same(
        (report["source_final_readback_completed"], report["entire_inventory_unchanged"]), (True, True)))
    check("archive transport does not grant native SOURCE or3043 admission", lambda: same(
        (report["execution_performed"], report["native_qualification"], report["full_SOURCE_admission"], report["full_3043_qualification"]),
        (False, None, None, None)))
    check("no binary payload or full-file log envelope in stdout", lambda: same(
        (len(stdout) < 2048, "base64" not in stdout, "function body" not in stdout), (True, True, True)))
    check("fresh evidence never overwritten", lambda: rejects(lambda: run(root, evidence), "fresh independent"), "negative")
    for name in ("native975-launch/REPORT.json", "native975/REPORT.json", "machine/result/REPORT.json"):
        r, e = fixture(); (r / name).unlink()
        rc, q, _ = run(r, e)
        check("missing exact terminal never success: " + name, lambda rc=rc, q=q, name=name: same(
            (rc, q["status"], name in q["missing_reports"]), (2, "INCOMPLETE_CAPTURE", True)), "negative")
    for field, wrong in (("status", "FAIL"), ("head", "b" * 40), ("run_id", "124"), ("attempt", "2"), ("cases", 974), ("error_calls", 1)):
        r, e = fixture(); p = r / "native975/REPORT.json"; value = json.loads(p.read_bytes()); value[field] = wrong; p.write_bytes(enc(value))
        rc, q, _ = run(r, e)
        check("invalid actual native report " + field, lambda rc=rc, q=q: same(
            (rc, q["status"], bool(q["invalid_reports"])), (2, "INCOMPLETE_CAPTURE", True)), "negative")
    for raw in (b'{"status":"a","status":"b"}', b'{"status":NaN}', b'\xff'):
        r, e = fixture(); (r / "native975/REPORT.json").write_bytes(raw)
        rc, q, _ = run(r, e)
        check("strict original report parser " + raw.hex(), lambda rc=rc, q=q: same((rc, bool(q["invalid_reports"])), (2, True)), "negative")
    for kind in ("symlink", "hardlink", "fifo"):
        r, e = fixture(); target = r / "unsafe"
        if kind == "symlink": target.symlink_to(r / "restored/source.hepta")
        elif kind == "hardlink": os.link(r / "restored/source.hepta", target)
        else: os.mkfifo(target)
        rc, q, _ = run(r, e)
        check("unsafe physical " + kind, lambda rc=rc, q=q: same((rc, q["status"], "error" in q),
              (2, "INCOMPLETE_CAPTURE", True)), "negative")
    r, e = fixture(); shutil.rmtree(r); rc, q, _ = run(r, e)
    check("missing native root yields durable incomplete report", lambda: same(
        (rc, q["status"], len(q["missing_reports"])), (2, "INCOMPLETE_CAPTURE", len(M.REQUIRED_REPORTS))), "negative")
    for name, limit in (("MAX_FILE", 16), ("MAX_TOTAL", 256), ("MAX_FILES", 3), ("MAX_DIRECTORIES", 2)):
        r, e = fixture(); prior = getattr(M, name)
        try:
            setattr(M, name, limit); rc, q, _ = run(r, e)
        finally: setattr(M, name, prior)
        check("independent transport bound " + name, lambda rc=rc, q=q: same((rc, q["status"]),
              (2, "INCOMPLETE_CAPTURE")), "negative")
    base = {"files": {M.NUMERICAL_ROOT + "/x": {"bytes": 1, "allocated_bytes": 4096}}, "directories": {M.NUMERICAL_ROOT: []}}
    for field, amount in (("bytes", M.NUMERICAL_LIMIT + 1), ("allocated_bytes", M.NUMERICAL_LIMIT + 1)):
        bad = copy.deepcopy(base); bad["files"][M.NUMERICAL_ROOT + "/x"][field] = amount
        check("original200MiB bound " + field, lambda bad=bad: rejects(lambda: M.numerical_inventory_check(bad), "original complete numerical"), "negative")
    prior = M.NUMERICAL_FILES
    try:
        M.NUMERICAL_FILES = 0
        check("original numerical file bound", lambda: rejects(lambda: M.numerical_inventory_check(base), "original complete numerical"), "negative")
    finally: M.NUMERICAL_FILES = prior
    r, e = fixture(); original_inventory = M.inventory; seen = [0]
    def added_inventory(path):
        seen[0] += 1
        if seen[0] == 2: (r / "late-extra").write_bytes(b"late")
        return original_inventory(path)
    try:
        M.inventory = added_inventory; rc, q, _ = run(r, e)
    finally: M.inventory = original_inventory
    check("new file after capture rejected by full closure", lambda: same((rc, q["entire_inventory_unchanged"]), (2, False)), "negative")
    r, e = fixture(); old_hash = M.stream_hash; seen = [0]
    def changed_hash(path, expected=None, destination=None):
        if Path(path) == r / "restored/source.hepta":
            seen[0] += 1
            if seen[0] == 2: Path(path).write_bytes(b"changed content\n")
        return old_hash(path, expected, destination)
    try:
        M.stream_hash = changed_hash; rc, q, _ = run(r, e)
    finally: M.stream_hash = old_hash
    check("whole source mutation during final reread rejected", lambda: same((rc, q["source_final_readback_completed"]), (2, False)), "negative")
    for bad_root, bad_head, bad_run, bad_attempt in (("wrong", HEAD, RUN, ATTEMPT),
         (None, "x" * 40, RUN, ATTEMPT), (None, HEAD, "0", ATTEMPT), (None, HEAD, RUN, "0")):
        r, e = fixture()
        check("strict declared live job identity " + str((bad_root, bad_head, bad_run, bad_attempt)),
              lambda r=r, e=e, bad_root=bad_root, bad_head=bad_head, bad_run=bad_run, bad_attempt=bad_attempt:
              rejects(lambda: M.collect(r if bad_root is None else r.parent / bad_root, e, bad_head, bad_run, bad_attempt)), "negative")


def reference_readback_checks(work):
    before = module(ROOT / "inputs/READ_REFERENCE_REPORTS.before.py", "_old_reference")
    after = module(ROOT / "production/READ_REFERENCE_REPORTS.py", "_new_reference")
    check("original reference64MiB per-file and256MiB aggregate intact", lambda: same(
        (before.MAX_FILE, before.MAX_TOTAL, after.MAX_FILE, after.MAX_TOTAL), (67108864, 268435456, 67108864, 268435456)))
    check("all original84 reference selected members identical", lambda: same(after.FILES, before.FILES))
    root, streams, evidence = [work / name for name in ("reference-root", "reference-streams", "reference-evidence")]
    root.mkdir(); streams.mkdir()
    names = ("native975-regression.stdout", "native975-regression.stderr", "native975-regression-report.json", "native975.stdout", "native975.stderr")
    for name in names:
        (streams / name).write_bytes(b'{"n":18446744073709551615}\n' if name.endswith("json") else (name + "\n").encode())
    old_argv = sys.argv
    try:
        sys.argv = [after.__file__, "--root", str(root), "--streams", str(streams), "--evidence", str(evidence)]
        with contextlib.redirect_stdout(io.StringIO()): after.main()
    finally: sys.argv = old_argv
    report = json.loads((evidence / "READBACK.json").read_bytes())
    for name in names:
        check("new exact reference log stream preserved " + name, lambda name=name: same(
            (evidence / "pipeline-streams" / name).read_bytes(), (streams / name).read_bytes()), "physical-read")
    check("reference transport neither claims missing reports nor numerical success", lambda: same(
        (bool(report["missing_files"]), report["missing_reports_are_not_passes"], report["native_qualification"]), (True, True, None)))


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    assert not args.output.exists()
    expected_inputs = {
        "current110-reference.before.yml": (9425, "aad341f3163b57b4b3d6a6d3cce669f47355f8b13a78f910cc85693af7ae25e6"),
        "READ_REFERENCE_REPORTS.before.py": (10907, "a8457b4b4ceddea3db1d82858cd06252d76d2a2f7706c738c63891b9cb254b85"),
        "current110-native.before.yml": (18227, "93852351f80509220ba6ccb13b74e49d9f7ff90bbf7e30ee6110a9e2ef0ebdb5")}
    for name, expected in expected_inputs.items():
        raw = (ROOT / "inputs" / name).read_bytes()
        check("whole prior published input " + name, lambda raw=raw, expected=expected: same(
            (len(raw), hashlib.sha256(raw).hexdigest()), expected), "whole-source")
    for name, before, after, count in (
        ("COMPLETE_WORKFLOW_INVERSE.json", "inputs/current110-reference.before.yml", "production/current110-reference.yml", 10),
        ("COMPLETE_REFERENCE_READBACK_INVERSE.json", "inputs/READ_REFERENCE_REPORTS.before.py", "production/READ_REFERENCE_REPORTS.py", 1),
        ("COMPLETE_NATIVE_READBACK_INVERSE.json", "inputs/READ_REFERENCE_REPORTS.before.py", "production/READ_NATIVE975_REPORTS.py", 1)):
        def inverse(name=name, before=before, after=after, count=count):
            q = replay(ROOT / name)
            assert q["before"]["whole_utf8"].encode() == (ROOT / before).read_bytes()
            assert q["after"]["whole_utf8"].encode() == (ROOT / after).read_bytes()
            assert len(q["edits"]) == count
        check("complete forward and reverse " + name, inverse, "whole-inverse")
    for path in sorted((ROOT / "production").glob("*.py")) + sorted((ROOT / "native975-controls").glob("*.py")):
        check("whole Python AST and compile " + str(path.relative_to(ROOT)), lambda path=path:
              compile(path.read_bytes(), str(path), "exec", dont_inherit=True, optimize=0), "syntax")
    old_fns, new_fns = functions(ROOT / "inputs/READ_REFERENCE_REPORTS.before.py"), functions(ROOT / "production/READ_NATIVE975_REPORTS.py")
    for name in ("need", "pin", "version", "clean", "save"):
        check("five original complete helper bodies: " + name, lambda name=name: same(old_fns[name], new_fns[name]), "whole-source")
    workflow_checks()
    with tempfile.TemporaryDirectory(prefix="native975-integration-check-", dir="/tmp") as temp:
        work = Path(temp)
        M = module(ROOT / "production/READ_NATIVE975_REPORTS.py", "_native_readback")
        filesystem_checks(M, work)
        reference_readback_checks(work)
        controls = work / "regression-controls"
        shutil.copytree(ROOT / "native975-controls", controls,
                        ignore=shutil.ignore_patterns("LOCAL_NATIVE975_CHECKS*.json", "__pycache__", "*.pyc"))
        result = work / "LOCAL_NATIVE975_CHECKS.actual.json"
        process = subprocess.run([sys.executable, "-I", "-S", "-B", str(controls / "CHECK_CI_NATIVE975.py"),
                                  "--output", str(result)], capture_output=True, timeout=40)
        assert process.returncode == 0 and not process.stderr, (process.returncode, process.stdout, process.stderr)
        original_checks = json.loads(result.read_bytes())
        check("all91 original native975 local source and boundary checks actually rerun", lambda: same(
            (original_checks["checks_count"], original_checks["actual_native_execution"], original_checks["numerical_qualification"]),
            (91, False, None)), "actual-local-regression")
        (ROOT / "NATIVE975_LOCAL91.actual.json").write_bytes(result.read_bytes())
    report = {"schema": "heptatorch.native975.same-live-job-integration.local-checks.v1",
              "status": "PASS_LOCAL_WORKFLOW_AND_FILESYSTEM_CHECKS_ONLY", "checks": CHECKS, "checks_count": len(CHECKS),
              "original_native975_regression_checks": 91, "original_reference72_workflow_command_unchanged": True,
              "source_populations_unchanged": {"original": 731, "additional": 244, "total": 975},
              "fixtures_are_not_actual_native_evidence": True, "actual_reference_execution": False,
              "actual_native_execution": False, "actual_CI_execution": False, "native_qualification": None,
              "root_checkout_modified": False, "Git_API_calls": 0, "H_calls": 0,
              "production_files": {str(p.relative_to(ROOT)): pin(p.read_bytes()) for p in sorted((ROOT / "production").iterdir()) if p.is_file()}}
    args.output.write_bytes(enc(report))
    print(json.dumps({"report": {"path": str(args.output), **pin(enc(report))}, "checks": len(CHECKS), "native975_checks": 91}, sort_keys=True))


if __name__ == "__main__":
    main()
