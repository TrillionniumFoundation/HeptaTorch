#!/usr/bin/env python3
"""Same-job ARM SOURCE followed by supervised full original/cached verifier equivalence."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import signal
import sys
import traceback
import types

PREFIX = "continuation/joint_cold_cost_review_v1/"
PUBLIC_FIELDS = ("GITHUB_ACTIONS", "GITHUB_REPOSITORY", "GITHUB_REF", "GITHUB_WORKFLOW",
                 "GITHUB_JOB", "GITHUB_SHA", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT",
                 "GITHUB_WORKSPACE", "RUNNER_TEMP")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def module(raw, path, name):
    result = types.ModuleType(name)
    result.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


def bootstrap(args):
    require(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
            and sys.flags.isolated == sys.flags.no_site == sys.flags.dont_write_bytecode == 1
            and sys.flags.optimize == 0 and os.uname().sysname == "Linux"
            and os.uname().machine == "aarch64", "actual unchanged isolated ARM CPython3.12")
    root, scope = Path(args.repository), Path(args.scope)
    require(root.is_absolute() and root.resolve(strict=True) == root and Path.cwd() == root
            and scope.is_absolute() and scope.resolve(strict=True) == scope, "actual canonical roots")
    public = {name: os.environ.get(name) for name in PUBLIC_FIELDS}
    require(all(type(v) is str and v and "\0" not in v for v in public.values())
            and public["GITHUB_ACTIONS"] == "true"
            and public["GITHUB_REPOSITORY"] == "TrillionniumFoundation/HeptaTorch"
            and public["GITHUB_REF"] == "refs/heads/hia/continuation-20261215"
            and public["GITHUB_JOB"] == "joint-source", "exact same-job public context")
    require(root == Path(public["GITHUB_WORKSPACE"]) / ".joint-repairs-current"
            and scope.parent == Path(public["RUNNER_TEMP"])
            and scope.name == "heptatorch-joint-repairs-source-" + public["GITHUB_RUN_ID"] + "-" + public["GITHUB_RUN_ATTEMPT"]
            and not scope.is_relative_to(Path(public["GITHUB_WORKSPACE"])), "unchanged original source scope")
    ip = Path(args.input)
    require(ip == root / PREFIX / "workflow-input.json", "fixed comparison workflow input")
    raw = ip.read_bytes()
    require(identity(raw)["sha256"] == args.input_sha256, "whole input SHA256")
    W = json.loads(raw)
    require(W["schema"] == "heptatorch.joint-cold-cost.workflow-input.v1"
            and W["workflow_name"] == public["GITHUB_WORKFLOW"]
            and W["comparison_seconds"] == 2040, "fixed source comparison contract and deadline")
    pin = W["programs"]["original_apply"]
    body = (root / pin["path"]).read_bytes()
    require(identity(body) == {key: pin[key] for key in ("blob_sha", "bytes", "sha256")}, "fixed original utilities")
    A = module(body, root / pin["path"], "local_cache_source_utilities")
    custody = A.Custody()
    A.no_links(root)
    A.no_links(scope)
    require(A.same(A.decode(custody.read(ip)), W), "strict whole workflow JSON")
    files, compiled = {}, []
    for pin in W["files"]:
        require(set(pin) == {"path", "blob_sha", "bytes", "sha256"} and pin["path"] not in files,
                "unique complete source pin")
        data = custody.read(A.relative(root, pin["path"]), pin, 1 << 20)
        files[pin["path"]] = data
        if pin["path"].endswith(".py"):
            compile(data, pin["path"], "exec", dont_inherit=True, optimize=0)
            compiled.append(pin)
    require(list(files) == sorted(files) and len(files) == W["file_count"]
            and len(compiled) == W["python_count"] and sum(map(len, files.values())) == W["full_file_bytes"],
            "complete workflow input population")
    require(Path(__file__).absolute() == root / W["programs"]["runner"]["path"], "fixed current runner")
    require(custody.read(root / ".git/HEAD") == (public["GITHUB_SHA"] + "\n").encode(),
            "exact current detached SHA")
    require(custody.read(root / W["workflow_path"]) ==
            W["workflow_template"].replace("@COST_WORKFLOW_SHA256@", args.input_sha256).encode(),
            "complete actual workflow template")
    JW = A.decode(files[W["original_workflow_input"]["path"]])
    CI = A.decode(files[W["comparison_input"]["path"]])
    pins = {p["path"]: p for p in W["files"]}
    for original in (JW["files"], CI["files"]):
        require(all(A.same(pins.get(p["path"]), p) for p in original), "both full independent input closures")
    require(CI["file_count"] == 111 and CI["python_count"] == 54
            and A.same(CI["source_input"], JW["core_input"])
            and A.same(CI["programs"]["original_apply"], JW["core_program"])
            and A.same(JW["deadlines_seconds"], {"recovery": 2040, "apply": 600}),
            "unchanged original source and exact comparison programs")
    for pin in W["programs"].values():
        require(A.same(pins.get(pin["path"]), pin), "same complete program identity")
    J = module(files[W["programs"]["original_runner"]["path"]],
               root / W["programs"]["original_runner"]["path"], "unchanged_source_parent")
    R = module(files[W["programs"]["phase_reader"]["path"]],
               root / W["programs"]["phase_reader"]["path"], "unchanged_stopped_reader")
    S = module(files[W["programs"]["outer"]["path"]],
               root / W["programs"]["outer"]["path"], "unchanged_outer_supervisor")
    require(S.PUBLIC_CONTEXT_FIELDS == list(PUBLIC_FIELDS)
            and S.source_parent_environment() == dict(PATH=os.defpath, LANG="C.UTF-8", LC_ALL="C.UTF-8", **public),
            "original BASE3 plus exact ten public fields")
    exe = Path(sys.executable).resolve(strict=True)
    custody.read(exe, limit=32 << 20)
    return A, custody, J, R, S, root, scope, W, JW, CI, public, exe, compiled


def source_admission(A, custody, R, S, root, scope, W, JW, public, exe):
    whole = R.read_json(A, custody, scope / "workflow-report.json")
    saved = whole["value"]
    require(saved["schema"] == "heptatorch.current-core.joint-repairs.actual-arm-source.v1"
            and saved["status"] == "PASS_ACTUAL_ARM_FOUR_REPAIR_SOURCE70_ONLY"
            and saved["complete_same_job_SOURCE"] is True and saved["actual_CPython_SOURCE"] is True
            and not saved.get("primary") and not saved.get("retention_error"),
            "this job's complete original successful SOURCE controller")
    require(all(saved[key] is False for key in ("actual_HIA_compilation", "actual_HIA_execution", "actual_Torch",
                "physical_relocation_verification", "native_numeric_qualification", "full_PyTorch_qualification"))
            and A.same(saved["actual_context"], public)
            and A.same(A.decode(custody.read(scope / "current-job.json", saved["context_record"])), public),
            "actual current context and no native grant")
    retained = Path(public["GITHUB_WORKSPACE"]) / ".joint-repairs-retained"
    require(custody.read(retained / ".git/HEAD") == (JW["retained_commit"] + "\n").encode(),
            "same immutable retained checkout")
    commands = {
        "recovery": [str(exe), "-I", "-S", "-B", str(root / JW["recovery_programs"]["recover"]["path"]),
                     "--repository", str(root), "--input", str(root / JW["recovery_input"]["path"]),
                     "--input-sha256", JW["recovery_input"]["sha256"], "--retained-root", str(retained),
                     "--output", str(scope / "recovered")],
        "apply": [str(exe), "-I", "-S", "-B", str(root / JW["core_program"]["path"]),
                  "--repository", str(root), "--input", str(root / JW["core_input"]["path"]),
                  "--input-sha256", JW["core_input"]["sha256"], "--source", str(scope / "recovered/source70"),
                  "--client", str(scope / "recovered/hardsigmoid-client14"), "--output", str(scope / "repair")]}
    require(set(saved["phases"]) == set(saved["phase_intents"]) == set(commands), "both original source phases")
    receipts = {}
    for name, argv in commands.items():
        seconds = JW["deadlines_seconds"][name]
        location = scope / (name + "-process")
        require(A.same(saved["phase_intents"][name], dict(argv=argv, seconds=seconds, directory=str(location))),
                "exact original phase intent")
        stopped = R.stopped(A, custody, S, location, argv, seconds, saved["phases"][name]["value"], {0})
        require(A.same(stopped, saved["phases"][name]), "complete original stopped process and both streams")
        receipts[name] = stopped["receipt"]
    proof = R.read_json(A, custody, scope / "complete-source-readback.json")
    require(A.same(saved["complete_source_readback"], proof["fact"])
            and proof["value"]["status"] == "PASS_COMPLETE_FOUR_REPAIR_SOURCE_STOPPED_READBACK_ONLY",
            "entire original SOURCE readback file")
    source = R.read_json(A, custody, scope / "repair/REPORT.json", limit=4 << 20)
    require(source["value"]["schema"] == A.SOURCE_SCHEMA and source["value"]["status"] == A.SOURCE_STATUS
            and A.same(proof["value"]["original_report"], source),
            "original complete SOURCE report and saved whole reader value")
    stop = R.read_json(A, custody, scope / "complete-stopped-source-readback.json")
    require(A.same(stop["fact"], saved["complete_stopped_SOURCE"])
            and A.same(stop["value"]["complete_source_readback"], proof["fact"]),
            "entire original final stopped-source record")
    return dict(workflow_report=whole["fact"], source_report=source["fact"],
                source_readback=proof["fact"], stopped_source_record=stop["fact"],
                complete_original_phase_receipts=receipts, actual_context=public)


def read_replay(A, custody, R, root, scope, W, CI):
    directory = scope / "cost-review/comparison"
    original = R.read_json(A, custody, directory / "REPORT.json")
    report = original["value"]
    require(report["schema"] == "heptatorch.joint-cold-cost.complete-source-replay.v1"
            and report["status"] == "PASS_COMPLETE_LOCAL_PARSE_CACHE_SOURCE_REPLAY_ONLY"
            and report["actual_CPython_SOURCE"] is True
            and not report.get("primary") and not report.get("retention_error"), "complete actual comparison report")
    require(all(report[key] is True for key in ("all_original_controls_unchanged", "full_reports_byte_identical",
                "all_seven_return_slots_including_raw_bytes_equal",
                "all_complete_read_operations_in_original_order_identical",
                "all_full_parse_return_structures_unmutated", "local_cache_only", "all_control_inputs_unchanged"))
            and all(report[key] is False for key in ("native_compilation", "actual_HIA", "actual_Torch",
                "native_qualification", "full_PyTorch_qualification", "persistent_cache")),
            "all original gates and no native or persistent-cache grant")
    require(report["original_target_aggregate_parses"] == 11
            and report["candidate_target_aggregate_parses"] == 4
            and report["removed_repeated_route_parses"] == 7
            and report["removed_repeated_parse_input_bytes_per_calculate"] == 102141164,
            "observed exact local reuse, not a time prediction")
    source = R.read_json(A, custody, scope / "repair/REPORT.json", limit=4 << 20)
    require(A.same(report["complete_original_SOURCE_report"], source["fact"]), "whole actual source report identity")
    expected = {k: v for k, v in source["value"].items()
                if k not in ("complete_input_custody", "all_input_bytes_and_nine_fields_unchanged")}
    observations, bodies, paths = {}, {}, ["REPORT.json", "seven-return-slots.json", "complete-identical-io-trace.json"]
    for role in ("original_apply", "candidate_apply"):
        item = report["versions"][role]
        rp, op = directory / (role + "-source-report.json"), directory / (role + "-observation.json")
        body = custody.read(rp, item["report"], 4 << 20)
        observed = R.read_json(A, custody, op)
        require(A.same(observed["fact"], item["observation"])
                and A.same(A.decode(body), expected), "every full original/cached SOURCE report field")
        value = observed["value"]
        require(value["role"] == role and A.same(value["program"], CI["programs"][role])
                and value["first_parse_count"] == 4 and value["all_original_family_SOURCE_controls_reran"] is True
                and value["all_bound_bytes_and_nine_fields_unchanged"] is True,
                "actual immutable code version and all family gates")
        require(value["complete_I_O_calls"] == report["complete_I_O_calls_each"]
                and value["whole_read_bytes"] == report["whole_physical_read_bytes_each"], "both actual full I/O counts")
        observations[role], bodies[role] = value, body
        paths.extend([rp.name, op.name])
    require(bodies["original_apply"] == bodies["candidate_apply"]
            and A.same(identity(bodies["original_apply"]), report["whole_equal_SOURCE_report_identity"]),
            "entire source reports equal byte for byte")
    left, right = observations["original_apply"], observations["candidate_apply"]
    require(left["repeated_route_parse_count"] == 7 and right["repeated_route_parse_count"] == 0
            and right["complete_route_parse_events"] == []
            and [row["package"] for row in left["complete_route_parse_events"]] == CI["original_call_scope"]["route_packages"]
            and A.same(left["complete_first_parse_results"], right["complete_first_parse_results"]),
            "all observed original repeat sites and all first parse results")
    for row in left["complete_first_parse_results"]:
        package = expected["complete_independent_calculations"]["standalone_complete_calculations"][row["package"]]
        require(A.same(row["aggregate"], package["complete_after_source70"][A.RUNTIME])
                and all(row[k] == package["runtime"][k] for k in ("functions", "blocks", "instructions"))
                and row["all_nested_dictionaries_lists_tuples_sets_unchanged"] is True,
                "complete original aggregate identities and no parser-return mutation")
    trace_path = directory / "complete-identical-io-trace.json"
    trace = A.decode(custody.read(trace_path, report["complete_identical_I_O_trace"], 64 << 20))
    require(type(trace) is list and len(trace) == report["complete_I_O_calls_each"]
            and sum(row["identity"]["bytes"] for row in trace) == report["whole_physical_read_bytes_each"],
            "entire original and candidate equality trace, not a sample")
    facts = report["complete_control_input_custody"]
    for row in trace:
        require(set(row) == {"path", "expected", "limit", "identity"}
                and row["path"] in facts and A.same(row["identity"], facts[row["path"]]["identity"])
                and type(row["limit"]) is int and 0 <= row["identity"]["bytes"] <= row["limit"],
                "every recorded whole read and byte limit")
        wanted = row["expected"]
        if wanted is not None:
            require(type(wanted) is dict and type(wanted.get("bytes")) is int
                    and all(wanted[key] == row["identity"][key] for key in ("bytes", "sha256"))
                    and ("blob_sha" not in wanted or wanted["blob_sha"] == row["identity"]["blob_sha"]),
                    "every original exact expected identity")
    for path, fact in facts.items():
        require(path == fact["path"], "exact full original custody path")
        custody.read(Path(path), fact["identity"], max(32 << 20, fact["identity"]["bytes"]))
        require(A.same(custody.files[path], fact), "whole bytes and all nine original physical fields")
    source_input = A.decode(custody.read(root / CI["source_input"]["path"], CI["source_input"]))
    contract = A.decode(custody.read(root / source_input["original_contract"]["path"], source_input["original_contract"]))
    old_manifest = A.decode(custody.read(root / W["original_manifest"]["path"], W["original_manifest"]))
    def byte_map(base, pins):
        return {name: {"complete_compared_bytes": identity(custody.read(base / name, pin))}
                for name, pin in pins.items()}
    old_summary = dict(expected["summary"])
    old_summary["source_sha256"] = old_manifest["runtime"]["sha256"]
    for key in ("functions", "blocks", "instructions"):
        old_summary[key] = old_manifest["runtime"][key]
    slots = [contract, byte_map(Path(expected["parent_source"]), contract["after_source70"]),
             byte_map(scope / "repair/client14", expected["after_client14"]),
             byte_map(scope / "repair/candidate", expected["after_source70"]),
             expected["routes"], old_summary, expected["complete_independent_calculations"]]
    slot_path = directory / "seven-return-slots.json"
    saved_slots = A.decode(custody.read(slot_path, report["complete_compared_return_manifest"], 4 << 20))
    require(A.same(slots, saved_slots), "all seven saved return slots and complete current source/client bytes")
    require(A.same(report["complete_original_five_family_controls"],
                   {name: identity(A.encode(value)) for name, value in expected["complete_original_SOURCE_controls"].items()})
            and len(expected["complete_original_SOURCE_controls"]) == 5, "all five complete original control reports")
    require(A.same(report["complete_compiled_source_population"],
                   [p for p in CI["files"] if p["path"].endswith(".py")]), "all original111 files and54 compiled programs")
    require(A.inventory(directory) == sorted(paths) and len(paths) == 7, "complete seven-output comparison tree")
    custody.stable()
    return dict(schema="heptatorch.joint-cold-cost.complete-stopped-replay.v1",
                status="PASS_COMPLETE_ORIGINAL_AND_CACHED_SOURCE_REPLAY_READBACK_ONLY",
                original_report=original["fact"], original_SOURCE_report=source["fact"],
                original_and_candidate_report_identity=report["whole_equal_SOURCE_report_identity"],
                complete_return_slots=report["complete_compared_return_manifest"],
                complete_identical_I_O_trace=report["complete_identical_I_O_trace"],
                complete_observations=observations, complete_output_names=sorted(paths),
                complete_read_count=report["complete_I_O_calls_each"],
                complete_read_bytes=report["whole_physical_read_bytes_each"],
                removed_route_parses=7, removed_parse_input_bytes=102141164,
                all_physical_inputs_and_outputs_whole_read=True,
                all_nine_physical_fields_unchanged=True, actual_CPython_SOURCE=True,
                actual_HIA=False, actual_Torch=False, native_qualification=False,
                full_PyTorch_qualification=False)


def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("repository", "input", "input-sha256", "scope"):
        ap.add_argument("--" + name, required=True)
    args = ap.parse_args()
    A, custody, J, R, S, root, scope, W, JW, CI, public, exe, compiled = bootstrap(args)
    output = scope / "cost-review"
    require(not output.exists() and not output.is_symlink(), "fresh same-job comparison phase")
    output.mkdir(mode=0o700)
    report = dict(schema="heptatorch.joint-cold-cost.actual-workflow.v1", status="RUNNING",
                  actual_context=public, complete_compiled_python=compiled,
                  actual_CPython_SOURCE=True, actual_HIA=False, actual_Torch=False,
                  native_qualification=False, full_PyTorch_qualification=False,
                  complete_original_source_and_local_replay=False)
    code = 1
    def interrupted(number, frame):
        raise RuntimeError("SOURCE comparison parent received signal " + str(number))
    previous = signal.signal(signal.SIGTERM, interrupted)
    try:
        before = source_admission(A, custody, R, S, root, scope, W, JW, public, exe)
        report["complete_original_source_before"] = before
        argv = [str(exe), "-I", "-S", "-B", str(root / W["programs"]["controls"]["path"]),
                "--repository", str(root), "--input", str(root / W["comparison_input"]["path"]),
                "--input-sha256", W["comparison_input"]["sha256"],
                "--repair", str(scope / "repair"), "--output", str(output / "comparison")]
        report["phase_intent"] = dict(argv=argv, seconds=2040, directory=str(output / "process"))
        phase = J.run_phase(A, custody, S, R, W, root, argv, output / "process", 2040)
        report["comparison_phase"] = phase
        readback = read_replay(A, custody, R, root, scope, W, CI)
        frozen = A.decode(A.encode(readback))
        report["complete_stopped_replay"] = A.put(output / "complete-stopped-replay.json", A.encode(frozen))
        original = R.read_json(A, custody, output / "comparison/REPORT.json")
        stdout = A.decode(custody.read(output / "process/runner.stdout", limit=64 << 20))
        require(A.same(stdout, dict(status=original["value"]["status"], report=original["fact"],
                    actual_CPython_SOURCE=True, actual_HIA=False, actual_Torch=False,
                    native_qualification=False, full_PyTorch_qualification=False)),
                "entire actual comparison stdout identifies the full original terminal report")
        stopped = R.stopped(A, custody, S, output / "process", argv, 2040, phase["value"], {0})
        require(A.same(stopped, phase), "complete stopped outer receipt and both whole streams")
        after = source_admission(A, custody, R, S, root, scope, W, JW, public, exe)
        require(A.same(before, after), "complete original source and same-job context unchanged")
        report["complete_original_source_after"] = after
        report["complete_replay_source_counts"] = dict(
            original_files=111, original_python=54, first_parses_each=4,
            original_route_parses=7, cached_route_parses=0, all_seven_return_slots_equal=True,
            all_five_complete_original_control_reports_equal=True,
            complete_IO_reads_each=frozen["complete_read_count"],
            complete_IO_bytes_each=frozen["complete_read_bytes"],
            repeated_parse_input_bytes_removed_per_calculate=102141164)
        report["observed_elapsed_seconds"] = {role: value["elapsed_seconds"]
            for role, value in frozen["complete_observations"].items()}
        report["elapsed_measurements_are_not_a_speedup_guarantee"] = True
        report.update(status="PASS_ACTUAL_ARM_LOCAL_PARSE_CACHE_SOURCE_EQUIVALENCE_ONLY",
                      complete_original_source_and_local_replay=True)
        code = 0
    except BaseException as error:
        report.update(status="FAIL_ARM_LOCAL_PARSE_CACHE_REPLAY_PRESERVED",
                      complete_original_source_and_local_replay=False,
                      primary=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
    finally:
        signal.signal(signal.SIGTERM, previous)
        try:
            custody.stable()
            report["complete_input_custody"] = custody.files
            report["all_bound_bytes_and_nine_fields_unchanged"] = True
        except BaseException as error:
            report["retention_error"] = dict(type=type(error).__name__, message=str(error),
                                             traceback=traceback.format_exc())
            report["status"] = "FAIL_ARM_LOCAL_PARSE_CACHE_REPLAY_CUSTODY_PRESERVED"
            report["complete_original_source_and_local_replay"] = False
            code = 1
        pin = A.put(output / "workflow-report.json", A.encode(report))
        summary = dict(schema="heptatorch.joint-cold-cost.workflow-summary.v1", status=report["status"],
                       report=pin, primary=report.get("primary"), retention_error=report.get("retention_error"),
                       complete_original_source_and_local_replay=report["complete_original_source_and_local_replay"],
                       complete_replay_source_counts=report.get("complete_replay_source_counts"),
                       observed_elapsed_seconds=report.get("observed_elapsed_seconds"),
                       actual_CPython_SOURCE=True, actual_HIA=False, actual_Torch=False,
                       native_qualification=False, full_PyTorch_qualification=False)
        A.put(output / "workflow-summary.json", A.encode(summary))
        print(json.dumps(summary, sort_keys=True, allow_nan=False), flush=True)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
