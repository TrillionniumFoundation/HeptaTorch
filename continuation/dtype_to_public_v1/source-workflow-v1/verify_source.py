#!/usr/bin/env python3
"""Whole-input and stopped-output checks for bounded public dtype conversion SOURCE."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import traceback

PREFIX = "continuation/dtype_to_public_v1/source-workflow-v1/"
FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
          "st_size", "st_mtime_ns", "st_ctime_ns")
PUBLIC_FIELDS = ("GITHUB_ACTIONS", "GITHUB_REPOSITORY", "GITHUB_REF", "GITHUB_WORKFLOW",
                 "GITHUB_WORKFLOW_REF", "GITHUB_WORKFLOW_SHA", "GITHUB_JOB", "GITHUB_SHA",
                 "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT", "GITHUB_WORKSPACE", "RUNNER_TEMP")
NO_RUNTIME = dict(actual_HIA=False, actual_Torch=False, actual_Owner_observed=False,
                  native_numeric_qualification=False, full_PyTorch_qualification=False)


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def same(a, b):
    if type(a) is not type(b):
        return False
    if type(a) is dict:
        return set(a) == set(b) and all(same(a[k], b[k]) for k in a)
    if type(a) in (list, tuple):
        return len(a) == len(b) and all(same(x, y) for x, y in zip(a, b))
    return a == b


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def relative(root, name):
    need(type(name) is str, "text repository path")
    path = PurePosixPath(name)
    need(not path.is_absolute() and str(path) == name and path.parts
         and all(part not in ("", ".", "..") for part in path.parts), "canonical repository-relative path")
    return root / path


def whole(path, pin=None, limit=64 << 20):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path and not any(p.is_symlink() for p in (path, *path.parents)),
         "one canonical path without symlinks")
    before = path.stat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
         and before.st_uid == os.geteuid() and 0 <= before.st_size <= limit, "owned complete bounded regular file")
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        raw = stream.read(before.st_size + 1)
        after = os.fstat(stream.fileno())
    final = path.stat()
    need(len(raw) == before.st_size and all(getattr(before, k) == getattr(opened, k)
         == getattr(after, k) == getattr(final, k) for k in FIELDS), "whole stable bytes and nine fields")
    found = identity(raw)
    if pin is not None:
        need(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"}
             and type(pin["bytes"]) is int
             and same(found, {k: pin[k] for k in ("blob_sha", "bytes", "sha256")}), "all three exact file identities")
    return raw, dict(path=str(path), identity=found, physical={k: getattr(final, k) for k in FIELDS})


def save(path, value):
    raw = encode(value)
    need(not path.exists() and not path.is_symlink(), "fresh complete result")
    with path.open("xb") as stream:
        need(stream.write(raw) == len(raw), "complete result write")
        stream.flush()
        os.fsync(stream.fileno())
    read, fact = whole(path)
    need(read == raw, "complete result readback")
    return fact


def inventory(root):
    rows = []
    for directory, dirs, files in os.walk(root, followlinks=False):
        base = Path(directory)
        need(not base.is_symlink(), "ordinary output directory")
        for name in dirs:
            p = base / name
            need(p.is_dir() and not p.is_symlink(), "ordinary output subdirectory")
        for name in files:
            p = base / name
            need(p.is_file() and not p.is_symlink(), "ordinary complete output file")
            rows.append(p.relative_to(root).as_posix())
    return sorted(rows)


def bootstrap(args):
    need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated == sys.flags.no_site == sys.flags.dont_write_bytecode == 1
         and sys.flags.optimize == 0, "actual isolated unoptimized CPython3.12")
    need(os.uname().sysname == "Linux" and os.uname().machine == "aarch64", "actual ARM SOURCE runner")
    context = {name: os.environ.get(name) for name in PUBLIC_FIELDS}
    need(all(type(value) is str and value and "\0" not in value for value in context.values()),
         "all twelve actual public job fields")
    need(context["GITHUB_ACTIONS"] == "true"
         and context["GITHUB_REPOSITORY"] == "TrillionniumFoundation/HeptaTorch"
         and context["GITHUB_REF"] == "refs/heads/hia/continuation-20261215"
         and context["GITHUB_JOB"] == "dtype-to-public-source"
         and context["GITHUB_WORKFLOW"] == "Dtype-only public conversion SOURCE"
         and context["GITHUB_WORKFLOW_SHA"] == context["GITHUB_SHA"], "fixed actual SOURCE job and current commit")
    root, scope, ip = (Path(getattr(args, key)) for key in ("repository", "scope", "input"))
    need(root == Path(context["GITHUB_WORKSPACE"]) and root.resolve(strict=True) == root
         and root.is_absolute() and Path.cwd() == root, "actual current checkout and cwd")
    need(scope.is_absolute() and scope.resolve(strict=True) == scope and scope.is_dir()
         and not any(p.is_symlink() for p in (scope, *scope.parents))
         and scope.parent == Path(context["RUNNER_TEMP"])
         and scope.name == "heptatorch-dtype-to-public-source-" + context["GITHUB_RUN_ID"] + "-" + context["GITHUB_RUN_ATTEMPT"]
         and not scope.is_relative_to(root), "fresh same-job SOURCE scope outside checkout")
    need(ip == root / PREFIX / "workflow-input.json", "fixed workflow-input path")
    raw, input_fact = whole(ip, limit=2 << 20)
    need(identity(raw)["sha256"] == args.input_sha256, "whole caller-pinned workflow input")
    W = json.loads(raw)
    need(W["schema"] == "heptatorch.dtype-to-public.source-workflow-input.v1"
         and same(W["qualification"], NO_RUNTIME)
         and W["source_execution_only"] is True, "fixed SOURCE-only contract")
    need(whole(root / ".git/HEAD")[0] == (context["GITHUB_SHA"] + "\n").encode("ascii"),
         "detached checkout is the actual current commit")
    workflow = W["workflow"]
    need(workflow["path"] == ".github/workflows/hia-dtype-to-public-source.yml"
         and context["GITHUB_WORKFLOW_REF"] == context["GITHUB_REPOSITORY"] + "/" + workflow["path"] + "@" + context["GITHUB_REF"],
         "this exact workflow path and current ref")
    workflow_raw, workflow_fact = whole(relative(root, workflow["path"]), limit=1 << 20)
    expected = workflow["complete_template"].replace("@WORKFLOW_INPUT_SHA256@", args.input_sha256).encode()
    need(workflow["complete_template"].count("@WORKFLOW_INPUT_SHA256@") == 4
         and workflow_raw == expected, "entire actual workflow equals the caller-bound generated template")
    need(Path(__file__).absolute() == root / W["programs"]["verify"]["path"],
         "whole current verifier entry")
    return root, scope, W, context, input_fact, workflow_fact


def checked_inputs(root, W):
    files, facts, compiled = {}, {}, []
    need(type(W["files"]) is list and len(W["files"]) == 46, "all complete dtype SOURCE and wrapper inputs")
    for pin in W["files"]:
        need(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"}
             and type(pin["path"]) is str and pin["path"] not in files, "unique exact four-field source pin")
        raw, fact = whole(relative(root, pin["path"]), pin, 1 << 20)
        files[pin["path"]], facts[pin["path"]] = raw, fact
        if pin["path"].endswith(".py"):
            compile(raw, str(root / pin["path"]), "exec", dont_inherit=True, optimize=0)
            compiled.append(pin)
    need(list(files) == sorted(files) and W["file_count"] == len(files)
         and W["python_count"] == len(compiled)
         and W["full_file_bytes"] == sum(len(raw) for raw in files.values()), "whole sorted source population")
    ready = json.loads(files[W["core_ready"]["path"]])
    need(ready["status"] == "READY_FINITE_DTYPE_TO_PUBLIC_SOURCE_NOT_EXECUTED"
         and same(ready["publication"]["files"], W["core_payloads"])
         and len(W["core_payloads"]) == 12, "complete fixed bounded dtype SOURCE candidate")
    declared = {pin["path"]: pin for pin in W["files"]}
    for pin in [*W["core_payloads"], W["core_ready"], W["source"]["input"], *W["programs"].values()]:
        need(same(declared.get(pin["path"]), pin), "all declared complete program and payload identities agree")
    I = json.loads(files[W["source"]["input"]["path"]])
    need(same(I["programs"]["apply"], W["programs"]["apply"])
         and same(W["source"]["input"], ready["executable"]["input"]), "fixed complete dtype apply and input")
    previous = json.loads(files[I["previous_input"]["path"]])
    kernel = json.loads(files[I["kernel_contract"]["path"]])
    candidates = [*I["programs"].values(), I["previous_input"], I["delta"], I["candidate"], I["kernel_contract"]]
    candidates += [*previous["programs"].values(), *previous["original_client14"].values(),
                   previous["source_basis"], previous["delta"], previous["candidate"], previous["required_hia_function"]]
    candidates += [kernel["original_source_ownership"], kernel["current_composition"]["input"],
                   kernel["current_composition"]["apply"], kernel["layout_function"],
                   kernel["upstream"]["tensor_conversions"], kernel["upstream"]["copy_kernel"], kernel["upstream"]["license"]]
    candidates += [row["unit"] for row in kernel["functions"]]
    runtime_map = {}
    for pin in candidates:
        if pin["path"] in runtime_map:
            need(same(runtime_map[pin["path"]], pin), "all repeated source roles have identical whole pins")
        runtime_map[pin["path"]] = pin
    runtime = [runtime_map[name] for name in sorted(runtime_map)]
    need(len(runtime) == 40 and same(runtime, W["source"]["complete_runtime_inputs"])
         and same(runtime_map, {pin["path"]: pin for pin in ready["executable"]["complete_runtime_inputs"]})
         and all(same(declared.get(pin["path"]), pin) for pin in runtime),
         "all40 exact complete runtime inputs independently reconstructed before execution")
    delta = json.loads(files[I["delta"]["path"]])
    need(same(delta["before"], ready["production"]["full_before14"])
         and same(delta["after"], ready["production"]["full_after14"]), "fixed complete before/after14")
    return I, delta, facts, compiled


def preflight(root, scope, W, context, input_fact, workflow_fact):
    need(set(p.name for p in scope.iterdir()) <= {"preflight.stdout", "preflight.stderr"},
         "source and readback have not started before preflight")
    I, delta, facts, compiled = checked_inputs(root, W)
    report = dict(schema="heptatorch.dtype-to-public.preflight.v1",
                  status="PASS_COMPLETE_DTYPE_TO_PUBLIC_SOURCE_INPUTS_ONLY",
                  actual_context=context, workflow_input=input_fact, actual_workflow=workflow_fact,
                  complete_source_files=facts, complete_python_compiles=compiled,
                  source_input=W["source"]["input"], source_runtime_input_count=40,
                  original_payload_count=12, complete_client_modules=14,
                  actual_CPython=True, dtype_controls_executed=False, **NO_RUNTIME)
    return save(scope / "preflight.json", report)


def check_original_clone_controls(C):
    clone_runtime = dict(NO_RUNTIME, public_clone_numeric_qualification=False)
    need(C["schema"] == "heptatorch.rankn-bool-public-clone.source-controls.v1"
         and C["status"] == "PASS_COMPLETE_FINITE_HIGH_RANK_BOOL_CLONE_SOURCE_ONLY"
         and C["before_total"] == 225 and C["candidate_total"] == 277
         and C["whole_observation_total"] == 502 and C["shared_observation_total"] == 225
         and C["unchanged_shared_observation_total"] == 215
         and C["candidate_extra_observation_total"] == 52
         and C["changed_complete_callables"] == 1
         and C["actual_CPython_SOURCE"] is True and C["synthetic_metadata_and_transport"] is True
         and C["all_fourteen_modules_compiled_and_imported"] is True
         and C["all_other_tensor_bytes_and_thirteen_files_unchanged"] is True
         and C["whole_prior_expanded_truth_SOURCE_qualification_transferred"] is False
         and all(C[key] is value for key, value in clone_runtime.items()),
         "all original finite SOURCE controls and their qualification boundary")
    for name, count, wrapped, refused, candidate in (
        ("complete_before", 225, 168, 57, False), ("complete_after", 277, 194, 83, True)):
        rows = C[name]
        need(rows["schema"] == "heptatorch.rankn-bool-public-clone.route-observations.v1"
             and rows["candidate"] is candidate and rows["all_controls"] == count
             and len(rows["controls"]) == count
             and len({row["case"] for row in rows["controls"]}) == count
             and rows["source_replies_wrapped"] == wrapped and rows["source_refusals"] == refused
             and rows["complete_canonical_module_count"] == 14 and rows["original_alias_count"] == 1
             and rows["isolated_registry_cleaned"] is True
             and rows["synthetic_metadata_and_transport"] is True
             and all(rows[key] is False for key in ("actual_HIA", "actual_Torch", "actual_Owner_observed",
                 "native_numeric_qualification", "public_clone_numeric_qualification")),
             "whole ordered original before/after observations")
    changed = [a["case"] for a, b in zip(C["complete_before"]["controls"],
               C["complete_after"]["controls"][:225]) if not same(a, b)]
    expected_changed = ["default/rank%d/bool/grad0/%s" % (rank, api)
                        for rank in (5, 32, 64) for api in ("method", "function")]
    expected_changed += ["empty/rank%d/%s" % (rank, api)
                         for rank in (5, 64) for api in ("method", "function")]
    need(changed == expected_changed == C["changed_shared_observations"],
         "only original ten complete observations changed; all215 remaining observations equal")
    mutations = C["complete_targeted_mutations"]
    need([row["control"] for row in mutations] == [
        "wrong-opcode", "wrong-action", "removed-dtype-gate", "removed-grad-gate",
        "expanded-low-rank-domain", "incorrect-result-domain", "missing-independent-handle-check"]
         and C["all_seven_mutations_rejected"] is True
         and all(row["error_type"] == "ValueError" and type(row["error_message"]) is str
                 and row["error_message"] and row["actual_call_exercised"] is True for row in mutations),
         "all seven complete actual mutation refusal records")
    return C


def readback(root, scope, W, context, input_fact, workflow_fact):
    I, delta, facts, compiled = checked_inputs(root, W)
    before_raw, before_fact = whole(scope / "preflight.json")
    before = json.loads(before_raw)
    need(before["status"] == "PASS_COMPLETE_DTYPE_TO_PUBLIC_SOURCE_INPUTS_ONLY"
         and same(before["actual_context"], context) and same(before["workflow_input"], input_fact)
         and same(before["actual_workflow"], workflow_fact)
         and same(before["complete_source_files"], facts)
         and same(before["complete_python_compiles"], compiled), "all preflight inputs and nine physical fields unchanged")
    exit_raw, exit_fact = whole(scope / "source.exit")
    need(exit_raw == b"0\n", "bounded complete dtype SOURCE process returned zero")
    stdout, stdout_fact = whole(scope / "source.stdout")
    stderr, stderr_fact = whole(scope / "source.stderr")
    source = scope / "source"
    report_raw, report_fact = whole(source / "REPORT.json")
    report = json.loads(report_raw)
    need(report["schema"] == "heptatorch.dtype-to.public-actual-source.v1"
         and report["status"] == "PASS_ACTUAL_DTYPE_TO_PUBLIC_SOURCE_ONLY"
         and report["actual_CPython_SOURCE"] is True
         and all(report[key] is value for key, value in NO_RUNTIME.items())
         and report["complete_original_hia_source_executed_here"] is False
         and report["current_hia_composition_changed"] is False
         and report["same_dtype_Owner_bytes_unchanged_inferred_from_source"] is False,
         "entire actual SOURCE report preserves every native/Owner qualification boundary")
    need(same(report["complete_delta"], dict(pin=I["delta"], value=delta))
         and same(report["complete_before14"], delta["before"])
         and same(report["complete_after14"], delta["after"])
         and same(report["complete_original_hia_contract"], I["kernel_contract"])
         and same(report["complete_input_files"],
                  {pin["path"]: pin for pin in W["source"]["complete_runtime_inputs"]}),
         "entire40 source input declaration and complete14 before/after identities")
    raw_input, unused = whole(root / W["source"]["input"]["path"], W["source"]["input"])
    need(same(report["input"], dict(path=str(root / W["source"]["input"]["path"]), **identity(raw_input))),
         "whole actual SOURCE input")
    execution = report["execution"]
    argv = [str(root / W["programs"]["apply"]["path"]), "--repository", str(root),
            "--input", str(root / W["source"]["input"]["path"]),
            "--input-sha256", W["source"]["input"]["sha256"], "--output", str(source)]
    need(set(execution) == {"python", "argv", "pid"} and execution["argv"] == argv
         and type(execution["pid"]) is int and execution["pid"] > 0
         and type(execution["python"]) is str and execution["python"].startswith("3.12."),
         "actual fixed CPython argv and positive producer PID")
    kernel_raw, unused = whole(root / I["kernel_contract"]["path"], I["kernel_contract"])
    kernel = json.loads(kernel_raw)
    functions = {}
    for item in kernel["functions"]:
        unit, unused = whole(root / item["unit"]["path"], item["unit"])
        body = item["body"].encode("utf-8")
        start = item["utf8_offset"]
        need(type(start) is int and start >= 0 and len(kernel["functions"]) == 20
             and unit[start:start + len(body)] == body and unit.count(body) == 1
             and same(identity(body), {key: item[key] for key in ("blob_sha", "bytes", "sha256")}),
             "each complete original HIA function is a unique exact unit substring")
        need(item["name"] not in functions, "unique original HIA function name")
        functions[item["name"]] = dict(unit=item["unit"], utf8_offset=start, **identity(body))
    need(same(report["complete_original_hia_functions"], functions),
         "all20 original HIA function identities and offsets unchanged")
    original = report["complete_original_clone_source"]
    need(original["schema"] == "heptatorch.rankn-bool-public-clone.actual-source.v1"
         and original["status"] == "PASS_ACTUAL_HIGH_RANK_BOOL_PUBLIC_CLONE_SOURCE_ONLY"
         and original["actual_CPython_SOURCE"] is True
         and all(original[key] is value for key, value in dict(NO_RUNTIME, public_clone_numeric_qualification=False).items())
         and same(original["complete_after14"], delta["before"]),
         "same-execution complete original clone SOURCE feeds this exact fourteen-file baseline")
    old_controls = check_original_clone_controls(original["complete_controls"])
    C = report["complete_controls"]
    need(C["schema"] == "heptatorch.dtype-to.public-source-controls.v1"
         and C["status"] == "PASS_COMPLETE_DTYPE_TO_PUBLIC_SOURCE_ONLY"
         and [C[key] for key in ("original_clone_observations", "preserved_clone_observations",
                                "dtype_observations", "whole_observation_total")] == [502, 277, 558, 1337]
         and C["actual_CPython_SOURCE"] is True and C["synthetic_metadata_and_transport"] is True
         and C["all_fourteen_modules_compiled_and_imported"] is True
         and C["all_other_tensor_bytes_and_thirteen_files_unchanged"] is True
         and type(C["unchanged_complete_callables"]) is int and C["unchanged_complete_callables"] > 0
         and C["added_complete_callables"] == 5
         and all(C[key] is value for key, value in NO_RUNTIME.items()),
         "all1337 finite complete observations and SOURCE-only qualification")
    preserved = C["complete_preserved_clone_controls"]
    need(same(preserved, old_controls["complete_after"]),
         "all277 complete old candidate observations remain exactly equal")
    dtype = C["complete_dtype_controls"]
    need(dtype["schema"] == "heptatorch.dtype-to.public-route-observations.v1"
         and dtype["all_controls"] == 558 and len(dtype["controls"]) == 558
         and len({row["case"] for row in dtype["controls"]}) == 558
         and same(dtype["counts"], dict(identity=116, conversion=303, refusal=139))
         and same(dtype["counts"], {name: sum(row["outcome"]["kind"] == name for row in dtype["controls"])
                                   for name in ("identity", "conversion", "refusal")})
         and dtype["complete_canonical_module_count"] == 14 and dtype["original_alias_count"] == 1
         and dtype["isolated_registry_cleaned"] is True and dtype["synthetic_metadata_and_transport"] is True
         and all(dtype[key] is value for key, value in NO_RUNTIME.items()),
         "complete558 real CPython route observations; only explicit synthetic metadata and replies")
    mutations = C["complete_targeted_mutations"]
    need([row["control"] for row in mutations] == [
        "wrong-opcode", "wrong-version", "wrong-target", "wrong-layout", "missing-autograd-refusal",
        "lost-identity", "wrong-result-domain", "accepted-alias-reply", "wrong-float-alias", "removed-dtype-domain"]
         and C["all_ten_mutations_rejected"] is True
         and all(row["error_type"] == "ValueError" and type(row["error_message"]) is str
                 and row["error_message"] and row["actual_call_exercised"] is True for row in mutations),
         "all ten complete actual targeted mutant-call refusals")
    client = {}
    for name, expected in delta["after"].items():
        path = source / "client14" / name
        body, fact = whole(path)
        need(same(fact["identity"], expected), "each complete emitted client module")
        client[name] = dict(path=str(path), **identity(body))
    need(same(client, report["complete_client14"])
         and inventory(source) == sorted(["REPORT.json"] + ["client14/" + name for name in delta["after"]]),
         "exact complete fifteen successful SOURCE output files")
    summary = json.loads(stdout)
    need(same(summary, dict(status=report["status"],
        report=dict(path=str(source / "REPORT.json"), **identity(report_raw)), complete_client14=client,
        original_clone_observations=502, original_clone_mutations=7,
        preserved_clone_observations=277, dtype_observations=558,
        whole_observation_total=1337, targeted_mutations=10,
        actual_CPython_SOURCE=True, actual_HIA=False, actual_Torch=False,
        native_numeric_qualification=False, full_PyTorch_qualification=False)),
        "entire original dtype producer stdout")
    I2, delta2, final_facts, final_compiled = checked_inputs(root, W)
    need(same(final_facts, facts) and same(final_compiled, compiled) and same(I2, I)
         and same(delta2, delta), "complete source remains unchanged after stopped readback")
    result = dict(schema="heptatorch.dtype-to-public.complete-stopped-source.v1",
                  status="PASS_COMPLETE_DTYPE_TO_PUBLIC_SOURCE_READBACK_ONLY",
                  actual_context=context, workflow_input=input_fact, actual_workflow=workflow_fact,
                  original_report=report_fact, original_source_exit=exit_fact,
                  original_stdout=stdout_fact, original_stderr=stderr_fact,
                  complete_client14=client, original_preflight=before_fact,
                  complete_source_files=facts, whole_observations=1337,
                  original_clone_mutations=old_controls["complete_targeted_mutations"],
                  targeted_mutations=mutations, complete_original_hia_functions=functions,
                  original_observation_records_reexecuted=False, actual_CPython_SOURCE=True,
                  **NO_RUNTIME)
    return save(scope / "readback.json", result)


def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("mode", choices=("preflight", "readback"))
    for name in ("repository", "input", "input-sha256", "scope"):
        ap.add_argument("--" + name, required=True)
    args = ap.parse_args()
    try:
        root, scope, W, context, ip, wp = bootstrap(args)
        result = (preflight if args.mode == "preflight" else readback)(root, scope, W, context, ip, wp)
        print(json.dumps(dict(mode=args.mode, report=result, **NO_RUNTIME), sort_keys=True), flush=True)
        return 0
    except BaseException as error:
        scope = Path(args.scope).absolute()
        if scope.is_dir() and scope.resolve(strict=True) == scope and not scope.is_symlink():
            failure = dict(schema="heptatorch.dtype-to-public.workflow-check-failure.v1",
                status="FAIL_COMPLETE_DTYPE_TO_PUBLIC_SOURCE_" + args.mode.upper(),
                error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()),
                **NO_RUNTIME)
            save(scope / (args.mode + "-failure.json"), failure)
        raise


if __name__ == "__main__":
    raise SystemExit(main())
