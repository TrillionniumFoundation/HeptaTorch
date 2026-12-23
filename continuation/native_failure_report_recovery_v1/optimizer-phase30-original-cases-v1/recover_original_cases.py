#!/usr/bin/env python3
"""Recover whole original optimizer case files without rerunning the failed computation."""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import traceback
import types

EXPECTED = json.loads(r'''{"repository":"TrillionniumFoundation/HeptaTorch","run":51332494702,"job":158583039501,"head":"5a4e3dee8516bbdf9b428a72b7f9bccafd69bcb9","workflow":".github/workflows/hia-optimizer-native-phase-diagnostics.yml","artifact":17667552665,"artifact_name":"optimizer-native-phase-actual-51332494702-1","artifact_bytes":14566450320,"artifact_digest":"sha256:448e241295d43bfbb84e67d17e37203fb283a81004ad55f52d04cd4f24637755","scope":"hia-optimizer-native-phase-51332494702-1","failed_step":"Execute all original optimizer30 cases in two native processes and one fixed Torch process"}''')
LIMITS = json.loads(r'''{"max_single_range_bytes":33554432,"max_transferred_bytes":134217728,"max_requests":256,"cache_block_bytes":1048576,"max_cache_bytes":12582912,"max_archive_members":200000,"max_member_bytes":16777216,"max_selected_bytes":67108864,"max_console_stderr_bytes":65536}''')
IDENTITY_KEYS = ("blob_sha", "bytes", "sha256")
FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
SCHEMA = "heptatorch.optimizer-phase30.original-cases-recovery-input.v1"
STATUS = "PASS_ACTUAL_SOURCE_FOR_EXACT_ORIGINAL99_MEMBERS"
SOURCE_STATUS = "heptatorch.optimizer-phase30.recovery-source.v1"
PREFIX = "continuation/native_failure_report_recovery_v1/optimizer-phase30-original-cases-v1/"

def need(ok, message):
    if not ok:
        raise ValueError(message)

def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")

def whole(path, limit=1 << 20):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path and not path.is_symlink(), "canonical whole regular file")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and 0 <= before.st_size <= limit,
         "whole file size, type and hardlink bound")
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        need(all(getattr(before, k) == getattr(opened, k) for k in FIELDS), "opened whole-file identity")
        raw = stream.read(before.st_size + 1)
        after = os.fstat(stream.fileno())
    final = path.lstat()
    need(len(raw) == before.st_size
         and all(getattr(before, k) == getattr(after, k) == getattr(final, k) for k in FIELDS),
         "complete unchanged whole-file read")
    return raw, dict(identity=identity(raw), physical={k:getattr(final, k) for k in FIELDS})

def save(path, raw):
    need(path.parent.resolve(strict=True) == path.parent and not path.is_symlink(), "canonical save parent")
    with path.open("xb") as stream:
        need(stream.write(raw) == len(raw), "whole exclusive write")
        stream.flush()
        os.fsync(stream.fileno())
    got, fact = whole(path, 16 << 20)
    need(got == raw, "whole saved readback")
    return fact

def load_module(root, pin, bodies, name):
    raw = bodies[pin["path"]]
    need(identity(raw) == {k:pin[k] for k in IDENTITY_KEYS}, "complete module source identity")
    module = types.ModuleType(name)
    module.__file__ = str(root / pin["path"])
    exec(compile(raw, module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module

def admission(I, custody):
    need(I["schema"] == SCHEMA and I["original"] == EXPECTED, "exact new failed run and artifact")
    need(I["limits"] == LIMITS, "unchanged original range and selected-member budgets")
    need(I["initial_archive_attempts"] == 0 and I["automatic_retries"] is False
         and I["old_artifact_budget_reset"] is False, "one new artifact session without old budget reset")
    full = custody["complete_files"]
    expected = sorted(p for p in full if
        re.fullmatch(r"children/(native-a|native-b|reference)/cases/[0-9]{2}-[^/]+\.json", p)
        or re.fullmatch(r"comparisons/(native-a-to-native-b|native-a-to-reference|native-b-to-reference)-"
                        r"(complete-views|versioned-observation-receipt|versioned-strict-result)\.json", p))
    need(len(expected) == 99 and len([p for p in expected if p.startswith("children/")]) == 90,
         "complete original90 case files and9 comparison files")
    selected = I["selected"]
    need(len(selected) == 99 and [r["relative"] for r in selected] == expected,
         "complete exact original member order")
    roles = set()
    total = 0
    by_side = {side:[] for side in ("native-a", "native-b", "reference")}
    for row in selected:
        rel = row["relative"]
        need(PurePosixPath(rel).as_posix() == rel and not PurePosixPath(rel).is_absolute()
             and ".." not in PurePosixPath(rel).parts, "fixed safe archive member path")
        need(row["role"] == rel.removesuffix(".json").replace("/", "--")
             and row["role"] not in roles, "complete unique member role")
        roles.add(row["role"])
        expected_identity = full[rel]["identity"]
        need(row["expected"] == expected_identity
             and set(expected_identity) == {"bytes", "sha256"}
             and type(expected_identity["bytes"]) is int
             and 0 <= expected_identity["bytes"] <= LIMITS["max_member_bytes"]
             and re.fullmatch(r"[0-9a-f]{64}", expected_identity["sha256"]) is not None,
             "complete original custody identity for every selected member")
        total += expected_identity["bytes"]
        if rel.startswith("children/"):
            side, name = rel.split("/")[1], rel.split("/")[-1]
            by_side[side].append(name)
        need(row["suffix"] == EXPECTED["scope"] + "/qualification/" + rel,
             "one exact original artifact scope")
    need(total == I["complete_selected_bytes"] <= LIMITS["max_selected_bytes"],
         "exact total complete selected bytes")
    need(all(len(names) == 30 and [int(n[:2]) for n in names] == list(range(30))
             for names in by_side.values())
         and by_side["native-a"] == by_side["native-b"] == by_side["reference"],
         "all30 original case names in both native processes and fixed Torch")
    need(I["emit_priority"][:3] == [
        "children--native-a--cases--27-typed-mixed-ordered-failure",
        "children--native-b--cases--27-typed-mixed-ordered-failure",
        "children--reference--cases--27-typed-mixed-ordered-failure"],
         "complete failed cases are emitted first")
    need(len(I["emit_priority"]) == len(set(I["emit_priority"]))
         and set(I["emit_priority"]) == roles, "one complete output role per original member")
    return dict(complete_cases=90, cases_per_process=30, complete_comparison_files=9,
                complete_members=99, complete_selected_bytes=total)

def fixed(root, input_path, input_sha):
    raw, fact = whole(input_path)
    need(identity(raw)["sha256"] == input_sha, "caller-bound complete fixed input")
    I = json.loads(raw)
    bodies, facts = {}, {}
    for pin in I["files"]:
        rel = pin["path"]
        need(rel not in bodies and not PurePosixPath(rel).is_absolute()
             and ".." not in PurePosixPath(rel).parts, "unique fixed repository source")
        body, physical = whole(root / rel)
        need(identity(body) == {k:pin[k] for k in IDENTITY_KEYS}, "fixed complete source " + rel)
        bodies[rel], facts[rel] = body, physical
    need(Path(__file__).absolute() == root / I["program"]["path"]
         and I["program"]["path"] == PREFIX + "recover_original_cases.py"
         and I["program"] in I["files"], "exact invoked complete checker")
    custody = json.loads(bodies[I["custody"]["path"]])
    plan = admission(I, custody)
    return I, bodies, facts, fact, custody, plan

def recheck(root, I, facts, input_path, input_fact):
    for pin in I["files"]:
        need(whole(root / pin["path"])[1] == facts[pin["path"]], "unchanged whole fixed source after execution")
    need(whole(input_path)[1] == input_fact, "unchanged input after execution")

def source(root, I, bodies, facts, input_path, input_fact, custody, plan, scope):
    out = scope / "source"
    out.mkdir(exist_ok=False)
    report = dict(schema=SOURCE_STATUS, status="RUNNING", actual_CPython=True, actual_file_IO=True,
                  actual_HTTP=False, actual_native=False, actual_Torch=False,
                  numerical_qualification_granted=False, complete_errors=[],
                  input_identity=input_fact["identity"], source_facts=facts, selected=plan)
    failure = None
    try:
        compiled = []
        for pin in I["files"]:
            if pin["path"].endswith(".py"):
                compile(bodies[pin["path"]], pin["path"], "exec", dont_inherit=True, optimize=0)
                compiled.append(pin)
        report["complete_compiled_python"] = compiled
        module = load_module(root, I["reader"], bodies, "original_optimizer_range_reader")
        need(module.RangeFile.__module__ == module.__name__, "original unmodified RangeFile implementation")
        controls = module.selftest(I["limits"])
        need(controls["status"] == "PASS" and controls["actual_HTTP"] is False, "all original range SOURCE controls")
        report["original_range_source_controls"] = controls
        emitter = load_module(root, I["emitter"], bodies, "original_source_bounded_emitter")
        emitter.controls(out)
        emitter_raw, emitter_fact = whole(out / "emitter-source-controls/report.json")
        emitter_report = json.loads(emitter_raw)
        need(emitter_report["passed_controls"] == 2 and emitter_report["actual_native"] is False
             and emitter_report["actual_Torch"] is False, "original two full-file emitter SOURCE controls")
        report["original_emitter_controls"] = dict(report=emitter_report, fact=emitter_fact)
        intent = json.loads(bodies[I["original_capture_intent"]["path"]])
        artifact = json.loads(bodies[I["original_artifact_metadata"]["path"]])
        frozen_jobs = dict(total_count=1, jobs=[intent["job_metadata"]])
        metadata(intent["run_metadata"], artifact, frozen_jobs)
        metadata_controls = [dict(name="whole-original-run-job-artifact-metadata", status="PASS")]
        for name, mutate in [
            ("changed-run-head", lambda r,a,j:r.__setitem__("head_sha", "0" * 40)),
            ("changed-artifact-digest", lambda r,a,j:a.__setitem__("digest", "sha256:" + "0" * 64)),
            ("changed-original-job", lambda r,a,j:j["jobs"][0].__setitem__("id", 1)),
            ("expired-original-artifact", lambda r,a,j:a.__setitem__("expired", True)),
            ("changed-failed-step", lambda r,a,j:j["jobs"][0]["steps"][47].__setitem__("name", "wrong step")),
        ]:
            rr, aa, jj = copy.deepcopy((intent["run_metadata"], artifact, frozen_jobs))
            mutate(rr, aa, jj)
            try:
                metadata(rr, aa, jj)
            except ValueError as error:
                metadata_controls.append(dict(name=name, status="REJECTED", error=str(error)))
            else:
                raise ValueError("invalid original metadata accepted " + name)
        need(len(metadata_controls) == 6, "complete original metadata positive plus five refusals")
        report["complete_metadata_controls"] = metadata_controls
        controls = [dict(name="exact-original99-custody-members", status="PASS")]
        mutations = [
            ("wrong-run", lambda v:v["original"].__setitem__("run", 1)),
            ("wrong-head", lambda v:v["original"].__setitem__("head", "0" * 40)),
            ("wrong-artifact", lambda v:v["original"].__setitem__("artifact", 1)),
            ("changed-range-budget", lambda v:v["limits"].__setitem__("max_transferred_bytes", 1)),
            ("missing-original-member", lambda v:v["selected"].pop()),
            ("changed-original-member-digest", lambda v:v["selected"][0]["expected"].__setitem__("sha256", "0" * 64)),
            ("wrong-original-scope", lambda v:v["selected"][0].__setitem__("suffix", "elsewhere/member.json")),
            ("unsafe-original-member", lambda v:v["selected"][0].__setitem__("relative", "../member.json")),
            ("duplicated-emission-role", lambda v:v["emit_priority"].append(v["emit_priority"][0])),
            ("prior-new-artifact-attempt", lambda v:v.__setitem__("initial_archive_attempts", 1)),
        ]
        for name, mutate in mutations:
            bad = copy.deepcopy(I)
            mutate(bad)
            try:
                admission(bad, custody)
            except ValueError as error:
                controls.append(dict(name=name, status="REJECTED", error=str(error)))
            else:
                raise ValueError("invalid original-artifact admission accepted " + name)
        need(len(controls) == 11, "one positive and ten artifact/custody boundary refusals")
        report["complete_admission_controls"] = controls
        recheck(root, I, facts, input_path, input_fact)
        report.update(status=STATUS, all_fixed_sources_unchanged=True, original_range_functions_unchanged=True)
    except BaseException as error:
        failure = error
        report.update(status="FAIL_RECOVERY_SOURCE", complete_errors=[traceback.format_exc()])
    save(out / "source-report.json", encode(report))
    if failure is not None:
        raise failure
    print(json.dumps(dict(status=report["status"], source_only=True, selected_members=99), sort_keys=True))

def metadata(run, artifact, jobs):
    E = EXPECTED
    need(run["id"] == E["run"] and run["head_sha"] == E["head"] and run["run_attempt"] == 1
         and run["status"] == "completed" and run["conclusion"] == "failure"
         and run["path"] == E["workflow"], "exact completed original failed phase-native run")
    need(artifact["id"] == E["artifact"] and artifact["name"] == E["artifact_name"]
         and artifact["size_in_bytes"] == E["artifact_bytes"] and artifact["digest"] == E["artifact_digest"]
         and artifact["expired"] is False and artifact["workflow_run"]["id"] == E["run"]
         and artifact["workflow_run"]["head_sha"] == E["head"], "exact new original artifact metadata")
    need(jobs["total_count"] == 1 and len(jobs["jobs"]) == 1, "one original failed native job")
    job = jobs["jobs"][0]
    need(job["id"] == E["job"] and job["run_id"] == E["run"] and job["head_sha"] == E["head"]
         and job["status"] == "completed" and job["conclusion"] == "failure" and job["name"] == "native",
         "exact original completed failed job")
    failed = [row for row in job["steps"] if row["conclusion"] == "failure"]
    need(len(failed) == 1 and failed[0]["number"] == 48
         and failed[0]["name"] == E["failed_step"] and failed[0]["status"] == "completed",
         "exact original unique failed collection step")

def recover(root, I, bodies, facts, input_path, input_fact, custody, plan, scope):
    source_raw, source_fact = whole(scope / "source/source-report.json")
    source_report = json.loads(source_raw)
    need(source_report["schema"] == SOURCE_STATUS and source_report["status"] == STATUS
         and source_report["complete_errors"] == [] and source_report["input_identity"] == input_fact["identity"]
         and source_report["source_facts"] == facts and source_report["selected"] == plan,
         "fresh same-job complete SOURCE must pass before any HTTP")
    out = scope / "recovery"
    out.mkdir(exist_ok=False)
    report = dict(schema="heptatorch.optimizer-phase30.original99-recovery.v1", status="FAIL_RECOVERY",
                  source_report=source_fact, input_identity=input_fact["identity"], selected=plan,
                  actual_CPython=True, actual_HTTP=False, actual_native=False, actual_Torch=False,
                  original_native_reexecuted=False, original_failure_reclassified=False,
                  whole_artifact_digest_verified=False, numerical_qualification_granted=False,
                  old_artifact_budget_reset=False, complete_errors=[])
    reader = None
    failure = None
    try:
        module = load_module(root, I["reader"], bodies, "original_optimizer_range_reader")
        token = os.environ.get("GH_TOKEN", "")
        need(bool(token), "read-only GitHub token")
        values = []
        for name, path in [
            ("original-run", "/actions/runs/" + str(EXPECTED["run"])),
            ("original-artifact", "/actions/artifacts/" + str(EXPECTED["artifact"])),
            ("original-jobs", "/actions/runs/" + str(EXPECTED["run"]) + "/jobs?filter=latest&per_page=100")]:
            raw, value = module.api_json(EXPECTED["repository"], path, token)
            save(out / (name + ".json"), raw)
            values.append(value)
        metadata(*values)
        url = module.signed_artifact_url(EXPECTED["repository"], EXPECTED["artifact"], token)
        reader = module.RangeFile(EXPECTED["artifact_bytes"],
                                  module.actual_fetch(url, EXPECTED["artifact_bytes"]), I["limits"])
        selectors = [dict(role=r["role"], suffix=r["suffix"], json=True, complete_json=False, fields=[])
                     for r in I["selected"]]
        report["actual_HTTP"] = True
        result = module.selected_members(reader, selectors, I["limits"], out)
        report["complete_member_recovery"] = result
        need(len(result["members"]) == 99 and all(r["status"] == "COMPLETE_ORIGINAL_MEMBER"
             for r in result["members"]), "all99 complete original members retained")
        verified = []
        for selected, row in zip(I["selected"], result["members"]):
            raw, fact = whole(out / (selected["role"] + ".json"), LIMITS["max_member_bytes"])
            expected = selected["expected"]
            need(row["role"] == selected["role"] and identity(raw)["bytes"] == expected["bytes"]
                 and identity(raw)["sha256"] == expected["sha256"]
                 and row["retained"]["bytes"] == expected["bytes"]
                 and row["retained"]["sha256"] == expected["sha256"],
                 "complete recovered original member matches original terminal custody")
            verified.append(dict(role=selected["role"], relative=selected["relative"], fact=fact))
        need(result["complete_selected_bytes"] == plan["complete_selected_bytes"], "exact original byte sum")
        report["complete_verified_original_members"] = verified
        recheck(root, I, facts, input_path, input_fact)
        need(whole(scope / "source/source-report.json")[1] == source_fact, "same-job SOURCE report unchanged")
        report["status"] = "PASS_ALL99_ORIGINAL_MEMBERS_RECOVERED_AND_CUSTODY_VERIFIED"
    except BaseException as error:
        failure = error
        report["complete_errors"] = [traceback.format_exc()]
    finally:
        if reader is not None:
            report.update(complete_HTTP_range_receipts=reader.ranges, complete_HTTP_range_attempts=reader.attempts,
                          actual_archive_bytes_transferred=reader.transferred,
                          requested_HTTP_range_bytes=reader.requested_bytes,
                          reserved_HTTP_response_read_bytes=reader.reserved_body_bytes,
                          HTTP_attempt_count=len(reader.attempts), failed_attempts_never_refunded=True)
        save(out / "recovery-report.json", encode(report))
    if failure is not None:
        raise failure
    print(json.dumps(dict(status=report["status"], complete_members=99,
                          original_failure_reclassified=False), sort_keys=True))

def emit(root, I, bodies, facts, input_path, input_fact, custody, plan, scope):
    module = load_module(root, I["emitter"], bodies, "original_complete_member_emitter")
    need(module.LIMIT == 2 << 20, "unchanged complete output console limit")
    module.PREFIX = "OPTIMIZER_PHASE30_ORIGINAL"
    recovered = (scope / "recovery").is_dir()
    roles = ([(role, "recovery/" + role + ".json") for role in I["emit_priority"][:3]]
             if recovered else [])
    roles.append(("source-report", "source/source-report.json"))
    roles.append(("original-emitter-controls", "source/emitter-source-controls/report.json"))
    if recovered:
        roles.append(("recovery-report", "recovery/recovery-report.json"))
        roles.extend((role, "recovery/" + role + ".json") for role in I["emit_priority"][3:])
    roles.extend([("source-stderr", "source.stderr"), ("recovery-stderr", "recovery.stderr"),
                  ("source-exit", "source-exit.json"), ("recovery-exit", "recovery-exit.json")])
    index = module.emit_complete_or_index(scope, roles, sys.stdout.buffer)
    need(index["actual_console_bytes"] <= 2 << 20 and index["partial_JSON_payload_emitted"] is False,
         "whole original files or explicit identity indexes")
    save(scope / "complete-emission-index.json", encode(index))

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("command", choices=("source", "recover", "emit"))
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,
         "exact isolated CPython3.12")
    root, scope = args.repository.absolute(), args.output.absolute()
    need(root.resolve(strict=True) == root and Path.cwd().resolve() == root, "canonical repository")
    need(scope.resolve(strict=True) == scope and not scope.is_symlink(), "canonical precreated output")
    args2 = fixed(root, args.input, args.input_sha256)
    globals()[args.command](root, *args2[:3], args.input, args2[3], *args2[4:], scope)

if __name__ == "__main__":
    main()
