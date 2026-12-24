#!/usr/bin/env python3
"""Complete original318 fixed-Torch observations with nonduplicating parent records.

All eleven original child selections, nine isolated boundaries and original
private-custody code run unchanged. Full original child/observation files remain.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import sys
import traceback
import types

PREFIX = "continuation/i64_heaviside_v1/"
PARENT_REFERENCE = json.loads("{\"path\":\"continuation/private_reference_cache_v1/reference.py\",\"blob_sha\":\"7f2f6810236c63e16cf3a86b78c6b8b17e78e951\",\"bytes\":50378,\"sha256\":\"4588d54983db4223c2c88701bd53d47ed31463f812bd1f4105f70992b14215dc\"}")
ORIGINAL_INPUT = json.loads("{\"path\":\"continuation/i64_heaviside_v1/original-reference-input.json\",\"blob_sha\":\"c1f0cfac2af51d940ec7dc0b68bef8cf07605e5b\",\"bytes\":6330,\"sha256\":\"3c77574ede65ab8e1ed50ae3c046d90a1cb4cdbb7f44ac7ed67dda45a2c5cc62\"}")
REPORT_LIMIT_BYTES = 64 << 20
SCHEMA = "heptatorch.i64-heaviside.execution-input.v1"
STATUS = "PASS_COMPLETE_ORIGINAL318_REFERENCE_WITH_PHYSICAL_CHILD_RECORDS"


def put_report(A, path, raw, mode=0o600):
    A.need(type(raw) is bytes and len(raw) <= REPORT_LIMIT_BYTES,
           "complete report exceeds fixed 64MiB write bound")
    path = Path(path)
    A.no_links(path.parent)
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, mode)
    with os.fdopen(fd, "wb") as stream:
        A.need(stream.write(raw) == len(raw), "short output write")
        stream.flush()
        os.fsync(stream.fileno())
    check = A.Custody()
    A.need(check.read(path, A.identity(raw), REPORT_LIMIT_BYTES) == raw,
           "whole output write/readback")
    return dict(path=str(path), **A.identity(raw))


def bootstrap(repository, input_path, input_sha256):
    root, input_path = Path(repository).absolute(), Path(input_path).absolute()
    path = root / PARENT_REFERENCE["path"]
    raw = path.read_bytes()
    identity = dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                    bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    if identity != {key: PARENT_REFERENCE[key] for key in identity}:
        raise ValueError("whole original cached-private reference implementation")
    R = types.ModuleType("heaviside_complete_original_reference")
    R.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), R.__dict__)
    A, custody, original, root, modules, bodies = R.bootstrap(
        root, root / ORIGINAL_INPUT["path"], ORIGINAL_INPUT["sha256"])
    custody.read(root / ORIGINAL_INPUT["path"], ORIGINAL_INPUT, 1 << 20)
    A.need(input_path == root / PREFIX / "execution-input.json",
           "exact complete execution input path")
    raw = custody.read(input_path, limit=2 << 20)
    A.need(A.identity(raw)["sha256"] == input_sha256, "whole caller-bound execution input")
    I = A.decode(raw)
    A.need(I["schema"] == SCHEMA and A.same(I["original_reference_input"], ORIGINAL_INPUT)
           and A.same(I["parent_reference"], PARENT_REFERENCE)
           and I["populations"]["original_reference_actions"] == 318
           and I["populations"]["original_reference_children"] == 11
           and I["populations"]["preserved_original_native_actions"] == 183
           and I["populations"]["new_heaviside_actions"] == 52,
           "fixed original and incremental populations")
    own = I["programs"]["original_reference_parent"]
    A.need(root / own["path"] == Path(__file__).absolute(), "exact complete parent wrapper")
    custody.read(Path(__file__).absolute(), own, 1 << 20)
    files = I["files"]
    A.need(len(files) == I["file_count"] and len({p["path"] for p in files}) == len(files),
           "one complete identity per runtime path")
    for pin in files:
        body = custody.read(A.relative(root, pin["path"]), pin, max(32 << 20, pin["bytes"]))
        if pin["path"].endswith(".py"):
            compile(body, pin["path"], "exec", dont_inherit=True, optimize=0)
    A.need(sum(p["path"].endswith(".py") for p in files) == I["python_count"]
           and sum(p["bytes"] for p in files) == I["full_file_bytes"],
           "entire exact runtime source closure")
    return A, custody, I, root, R, original, modules, bodies


def fact(A, custody, path):
    return A.decode(A.encode(custody.files[str(Path(path).absolute())]))


def save(A, custody, path, value):
    pin = put_report(A, path, A.encode(value))
    custody.read(path, pin, REPORT_LIMIT_BYTES)
    return dict(pin=pin, fact=fact(A, custody, path))


def inventory(A, custody, output):
    rows = []
    for name in A.inventory(output):
        path = A.relative(output, name)
        raw = custody.read(path, limit=REPORT_LIMIT_BYTES)
        rows.append(dict(path=name, identity=A.identity(raw), fact=fact(A, custody, path)))
    return rows


def observation_record(A, custody, selection, path, value):
    raw = custody.read(path, limit=32 << 20)
    A.need(raw == A.encode(value) and A.same(value["selection"], selection),
           "whole original observation writer and returned value")
    child = value["child_report"]
    return dict(selection=selection, observation=dict(pin=dict(path=str(path), **A.identity(raw)),
        fact=fact(A, custody, path)), child_execution_evidence=dict(
            complete_report=value["child_report_fact"],
            actual_Torch_executed=None if child is None else child["actual_Torch_executed"],
            signal=value["signal"], observation_error=value["error"]))


def read_observation(A, custody, root, R, original, modules, bodies, prep,
                     original_input_path, output, row, selected):
    area = output / selected["id"]
    path = area / "observation.json"
    A.need(row["observation"]["pin"]["path"] == str(path)
           and A.same(row["selection"], selected), "exact original selection and observation path")
    raw = custody.read(path, row["observation"]["pin"], 32 << 20)
    value = A.decode(raw)
    A.need(A.same(row, observation_record(A, custody, selected, path, value))
           and value["error"] is None and value["signal"] is None,
           "entire original normal observation and physical fact")
    argv = [prep["python"], "-I", "-B", str(root / original["programs"]["reference"]["path"]),
            "child", "--repository", str(root), "--input", str(original_input_path),
            "--input-sha256", ORIGINAL_INPUT["sha256"], "--reference-root", prep["reference_root"],
            "--selection", selected["id"], "--output", str(area / "output")]
    A.need(A.same(value["argv"], argv) and value["process_directory"] == str(area / "process")
           and value["child_output"] == str(area / "output"), "exact original complete child argv and roots")
    intent = A.decode(custody.read(area / "process/intent.json", limit=1 << 20))
    A.need(A.same(intent, dict(argv=argv, cwd=str(root), timeout_seconds=600, environment=R.BASE_ENV)),
           "whole original process intent and unchanged BASE3/600")
    terminal = R.full_terminal(A, custody, area / "process",
                              value["original_terminal"]["receipt"], argv, 600)
    A.need(A.same(terminal, value["original_terminal"])
           and terminal["receipt"]["exit_code"] == 0
           and terminal["receipt"]["forced_cleanup"] is False
           and "timed_out" not in terminal["receipt"]
           and terminal["receipt"]["terminated_process_groups"] == [],
           "all original process receipts, both streams and full stop")
    env, private = R.original_boundary(A, custody, root, bodies)
    whole = private.read(env, area / "output", area / "process", terminal["receipt"], argv, 600)
    A.need(A.same(whole, value["complete_private_readback"]), "all original private custody recomputed")
    child_path = area / "output/report.json"
    child_raw = custody.read(child_path, value["child_report_fact"]["identity"], 32 << 20)
    child = A.decode(child_raw)
    A.need(A.same(child, value["child_report"])
           and A.same(fact(A, custody, child_path), value["child_report_fact"])
           and child["schema"] == "heptatorch.i64-incremental.actual-reference-child.v1"
           and child["status"] == "PASS_ACTUAL_FIXED_TORCH_REFERENCE_CHILD"
           and A.same(child["selection"], selected)
           and A.same(child["complete_preparation"], R.preparation_binding(prep))
           and child["primary_failure"] is None and child["retention_failures"] == []
           and child["actual_Torch_executed"] is True and child["native_HIA_executed"] is False
           and child["complete_original_private_finish"] is True
           and child["target_source_qualification"] is False
           and child["source_semantics_commit"] == R.SOURCE_COMMIT
           and child["actual_oracle_build_commit"] == R.ORACLE_COMMIT
           and child["torch_identity"]["version"] == R.ORACLE_VERSION
           and child["torch_identity"]["git_version"] == R.ORACLE_COMMIT,
           "whole successful original fixed-wheel child")
    summary = A.decode(custody.read(area / "process/runner.stdout"))
    A.need(A.same(summary, dict(status=child["status"],
                               report=dict(path=str(child_path), **A.identity(child_raw)))),
           "whole original stdout binds complete child report")
    module = modules[selected["family"] + "_cases"]
    originals = {x["id"]: x for x in module.cases()}
    A.need(len(child["cases"]) == len(child["case_relations"]) == len(selected["selections"]),
           "complete original child row count")
    file_count = 0
    for number, (chosen, observed, relation) in enumerate(
            zip(selected["selections"], child["cases"], child["case_relations"])):
        case = originals[chosen["case_id"]]
        A.need(set(observed) == {"input", "left", "right", "results"}
               and A.same(observed["input"], case)
               and len(observed["results"]) == len(chosen["actions"]),
               "whole original source case and every selected action")
        for side in ("left", "right"):
            R.check_input(A, observed[side], case[side])
        A.need(relation["relation"] == case["relation"]
               and relation["same_Tensor"] is (case["relation"] == "same-handle")
               and relation["same_Storage"] is (case["relation"] != "independent"),
               "actual original Tensor/Storage relation")
        for action, result in zip(chosen["actions"], observed["results"]):
            R.check_result(A, module, case, result, action)
            before = A.decode(custody.read(area / "output" /
                ("before-%03d-action-%d.json" % (number, action)), limit=1 << 20))
            A.need(set(before) == {"schema", "case", "action", "name", "left", "right",
                                  "actual_process_pid", "actual_python"}
                   and before["schema"] == "heptatorch.i64-reference.before-actual-call.v1"
                   and A.same(before["case"], case) and type(before["action"]) is int
                   and before["action"] == action and before["name"] == module.ACTIONS[action]
                   and A.same(before["left"], observed["left"])
                   and A.same(before["right"], observed["right"])
                   and before["actual_python"] == child["torch_identity"]["python"]
                   and before["actual_process_pid"] == str(terminal["receipt"]["pid"]),
                   "complete original before-call record and actual supervised PID")
            actual = A.decode(custody.read(area / "output" /
                ("observed-%03d-action-%d.json" % (number, action)), limit=1 << 20))
            A.need(A.same(actual, result), "complete independently retained actual result")
            file_count += 2
    return value, file_count


def run(args):
    A, custody, I, root, R, original, modules, bodies = bootstrap(
        args.repository, args.input, args.input_sha256)
    A.need(platform.machine() == "x86_64", "original fixed x86-64 wheel")
    output = Path(args.output).absolute()
    A.no_links(output.parent)
    A.need(output.parent.is_dir() and not output.exists() and not output.is_symlink()
           and not output.is_relative_to(root), "fresh original-reference evidence")
    output.mkdir(mode=0o700)
    report = dict(schema="heptatorch.i64-heaviside.original-reference-parent.v1",
        status="ENTERED_ONCE", plan=R.case_plan(A, modules), original_reference=PARENT_REFERENCE,
        original_input=ORIGINAL_INPUT, observations=[], families={}, preparation=None,
        primary_failure=None, retention_failures=[], complete_artifacts=None, complete_input_custody=None,
        actual_Torch=False, actual_HIA=False, target_source_qualification=False, full_PyTorch_qualification=False)
    primary = None
    try:
        prep = R.preparation(A, custody, root, args.reference_root)
        report["preparation"] = save(A, custody, output / "preparation.json", prep)
        for selected in report["plan"]:
            value = R.run_one(A, custody, root, original, modules, bodies, prep,
                root / ORIGINAL_INPUT["path"], ORIGINAL_INPUT["sha256"], selected, output)
            value = A.decode(A.encode(value))
            report["observations"].append(observation_record(
                A, custody, selected, output / selected["id"] / "observation.json", value))
        A.need(len(report["observations"]) == 11 and
               all(row["child_execution_evidence"]["observation_error"] is None
                   and row["child_execution_evidence"]["signal"] is None
                   and row["child_execution_evidence"]["actual_Torch_executed"] is True
                   for row in report["observations"]), "all eleven original children completed normally")
        for family in ("shift", "divrem"):
            def complete_observations():
                for row, selected in zip(report["observations"], report["plan"]):
                    if selected["family"] == family:
                        value, _ = read_observation(A, custody, root, R, original, modules, bodies, prep,
                            root / ORIGINAL_INPUT["path"], output, row, selected)
                        yield value
            value = R.family_report(A, original, modules[family + "_cases"], family, complete_observations())
            raw = A.encode(value)
            A.need(len(raw) <= 16 << 20, "whole family fits unchanged native16MiB contract")
            report["families"][family] = save(A, custody, output / (family + "-reference.json"), value)
    except BaseException as error:
        primary = error
        report["primary_failure"] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
    finally:
        states = [row["child_execution_evidence"]["actual_Torch_executed"] for row in report["observations"]]
        report["actual_Torch"] = True if any(x is True for x in states) else None if any(x is None for x in states) else False
        try:
            report["complete_artifacts"] = save(A, custody, output / "complete-artifacts.json",
                dict(schema="heptatorch.i64-heaviside.original-reference-artifacts.v1",
                     files=inventory(A, custody, output)))
            custody.stable()
            report["complete_input_custody"] = save(A, custody, output / "complete-input-custody.json",
                                                   A.decode(A.encode(custody.files)))
        except BaseException as error:
            report["retention_failures"].append(dict(type=type(error).__name__, message=str(error),
                                                    traceback=traceback.format_exc()))
            if primary is None:
                primary = error
        report["status"] = STATUS if primary is None else "FAIL_COMPLETE_ORIGINAL318_REFERENCE"
        pin = put_report(A, output / "reference-report.json", A.encode(report))
        print(json.dumps(dict(status=report["status"], report=pin), sort_keys=True), flush=True)
    if primary is not None:
        raise primary
    return report


def read_complete_reference(repository, input_path, input_sha256, output):
    A, custody, I, root, R, original, modules, bodies = bootstrap(repository, input_path, input_sha256)
    output = Path(output).absolute()
    path = output / "reference-report.json"
    raw = custody.read(path, limit=REPORT_LIMIT_BYTES)
    report = A.decode(raw)
    plan = R.case_plan(A, modules)
    A.need(raw == A.encode(report) and report["schema"] == "heptatorch.i64-heaviside.original-reference-parent.v1"
           and report["status"] == STATUS and report["primary_failure"] is None
           and report["retention_failures"] == [] and A.same(report["plan"], plan)
           and A.same(report["original_reference"], PARENT_REFERENCE)
           and A.same(report["original_input"], ORIGINAL_INPUT)
           and len(report["observations"]) == 11 and set(report["families"]) == {"shift", "divrem"}
           and report["actual_Torch"] is True and report["actual_HIA"] is False
           and report["target_source_qualification"] is False and report["full_PyTorch_qualification"] is False,
           "whole original318-reference parent success")
    for role, name in (("preparation", "preparation.json"), ("complete_artifacts", "complete-artifacts.json"),
                       ("complete_input_custody", "complete-input-custody.json")):
        value = report[role]
        file = output / name
        A.need(value["pin"]["path"] == str(file), "exact whole parent record role")
        custody.read(file, value["pin"], REPORT_LIMIT_BYTES)
        A.need(A.same(fact(A, custody, file), value["fact"]), "whole original parent record physical fact")
    saved_prep = A.decode(custody.read(output / "preparation.json", report["preparation"]["pin"], REPORT_LIMIT_BYTES))
    prep = R.preparation(A, custody, root, saved_prep["reference_root"])
    A.need(A.same(prep, saved_prep), "all original preparation reports and physical entities recomputed")
    census = A.decode(custody.read(output / "complete-artifacts.json", report["complete_artifacts"]["pin"],
                                  REPORT_LIMIT_BYTES))
    A.need(census["schema"] == "heptatorch.i64-heaviside.original-reference-artifacts.v1",
           "whole original artifact census")
    names = [row["path"] for row in census["files"]]
    A.need(len(names) == len(set(names))
           and A.inventory(output) == sorted(names + ["complete-artifacts.json",
                 "complete-input-custody.json", "reference-report.json"]),
           "complete exact parent output tree")
    for row in census["files"]:
        file = A.relative(output, row["path"])
        custody.read(file, row["identity"], REPORT_LIMIT_BYTES)
        A.need(A.same(fact(A, custody, file), row["fact"]), "all original artifacts and nine physical fields")
    counters = dict(files=0, children=0, observations=0)
    family_files = {}
    for family in ("shift", "divrem"):
        def complete_observations():
            for row, selected in zip(report["observations"], plan):
                if selected["family"] == family:
                    value, count = read_observation(A, custody, root, R, original, modules, bodies, prep,
                        root / ORIGINAL_INPUT["path"], output, row, selected)
                    counters["files"] += count
                    counters["children"] += 1
                    counters["observations"] += count // 2
                    yield value
        wanted = R.family_report(A, original, modules[family + "_cases"], family, complete_observations())
        selected = report["families"][family]
        file = output / (family + "-reference.json")
        A.need(selected["pin"]["path"] == str(file), "exact original actual family file")
        body = custody.read(file, selected["pin"], 16 << 20)
        A.need(body == A.encode(wanted) and A.same(fact(A, custody, file), selected["fact"]),
               "whole original family regenerated through unchanged family_report")
        family_files[family] = dict(pin=selected["pin"], fact=selected["fact"], value=wanted)
    A.need(counters == dict(files=636, children=11, observations=318),
           "all original318 attempts,636 before/result files and11 children")
    original_inputs = A.decode(custody.read(output / "complete-input-custody.json",
                                           report["complete_input_custody"]["pin"], REPORT_LIMIT_BYTES))
    A.need(type(original_inputs) is dict and set(original_inputs) <= set(custody.files),
           "all original physical input paths independently reconstructed")
    for name, value in original_inputs.items():
        A.need(A.same(value, custody.files[name]), "entire original physical input fact unchanged")
    custody.stable()
    return dict(schema="heptatorch.i64-heaviside.original-reference-readback.v1",
        status="PASS_COMPLETE_ORIGINAL318_STOPPED_REFERENCE",
        complete_report=dict(fact=fact(A, custody, path), value=report),
        complete_family_files=family_files, complete_original_input_file=report["complete_input_custody"],
        complete_original_artifact_file=report["complete_artifacts"],
        original_private_child_records=report["observations"], counters=counters,
        original_private_begin_finish_read_unchanged=True, actual_Torch_rerun=False, actual_HIA=False,
        target_source_qualification=False, full_PyTorch_qualification=False)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("mode", choices=("source", "run", "read"))
    for name in ("repository", "input", "input-sha256"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--reference-root")
    parser.add_argument("--output")
    args = parser.parse_args()
    if args.mode == "source":
        A, custody, I, root, R, original, modules, bodies = bootstrap(
            args.repository, args.input, args.input_sha256)
        plan = R.case_plan(A, modules)
        custody.stable()
        print(json.dumps(dict(schema="heptatorch.i64-heaviside.original-reference-source.v1",
            status="PASS_COMPLETE_ORIGINAL318_REFERENCE_PARENT_SOURCE_ONLY", plan=plan,
            original_cases=77, original_actions=318, original_children=11, isolated_boundaries=9,
            actual_Torch=False, actual_HIA=False, qualification=False), sort_keys=True), flush=True)
        return 0
    if args.output is None or (args.mode == "run" and args.reference_root is None):
        parser.error("output and run reference-root are required")
    if args.mode == "run":
        run(args)
    else:
        result = read_complete_reference(args.repository, args.input, args.input_sha256, args.output)
        print(json.dumps(dict(status=result["status"],
            families={name:value["pin"] for name,value in result["complete_family_files"].items()},
            actual_Torch_rerun=False, actual_HIA=False), sort_keys=True), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
