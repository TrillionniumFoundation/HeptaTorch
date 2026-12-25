#!/usr/bin/env python3
"""Inactive outer adapter for exact4396 observing SOURCE and64-unit cold build/read."""
import argparse
import gzip
import hashlib
import os
from pathlib import Path
import platform
import stat
import sys
import traceback
import types

PREFIX = "continuation/main64_object_layout_observation_v1/outer-source-adapter-v1/"
JOB = "main4396-source-cold"
CURRENT = ".main4396-source-cold-current"
RETAINED = ".main4396-source-cold-retained"
SCHEMA = "heptatorch.main4396-observing-two-cold.workflow-input.v1"
SOURCE_PROFILE = "main-f32-current86-adamw-fourteen-conv-pair-public-source-v1"
DRIVER_VARIANT = "main64-object-layout-observation-v1"
COLD = {"path":"continuation/main64_object_layout_observation_v1/cold-source-adapter-v1/qualify_two_cold.py","blob_sha":"3023d0a41ccefad0a63e095a4d5ca0b1aa2d11d7","bytes":32152,"sha256":"af7fc3b2a533f6af4878d1ef1c6afef2b9a9bb4b10d5b22e53218ef5143d3571"}
COLD_INPUT = {"path":"continuation/main64_object_layout_observation_v1/cold-source-adapter-v1/input.json","blob_sha":"dce6602216b975b0682dc978911f8f1207512ecc","bytes":162504,"sha256":"938fd1337f1505a321f373ba831f8fa63cfe3c415786c3d04757333eda7b634c"}
UTILITY = {"blob_sha":"65b261e0e5d5ca121a974bd6c77d16839705ff46","bytes":82855,"path":"continuation/integrated_root_seed_profile_v1/build.py","sha256":"487ffdbb74325a8b9d0e1085f55f3f23201a7e0102b2c73c5eb27ae9a110ff42"}
FIELDS = ("GITHUB_ACTIONS", "GITHUB_REPOSITORY", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT",
          "GITHUB_JOB", "GITHUB_SHA", "GITHUB_REF", "GITHUB_WORKFLOW",
          "GITHUB_WORKSPACE", "RUNNER_OS", "RUNNER_TEMP")
STATUS = "PASS_ACTUAL_MAIN4396_OBSERVING_SOURCE_AND_TWO_COLD_BUILD_ONLY"

def require(ok, message):
    if not ok:
        raise ValueError(message)

def identity(raw):
    return {"blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode()
                                    + b"\0" + raw).hexdigest(),
            "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def initial_read(path, pin):
    require(not path.is_symlink() and path.is_file(), "regular initial file")
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        raw = stream.read()
        after = os.fstat(stream.fileno())
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size",
              "st_mtime_ns", "st_ctime_ns")
    require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
            and all(getattr(before, k) == getattr(after, k)
                    == getattr(path.lstat(), k) for k in fields),
            "initial complete file remained fixed")
    require(identity(raw) == {k: pin[k] for k in ("blob_sha", "bytes", "sha256")},
            "complete fixed initial program identity")
    return raw


def module(raw, path, name):
    value = types.ModuleType(name)
    value.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def setup(repository, input_path, input_sha256, scope):
    require(__debug__ and sys.version_info[:2] == (3, 12)
            and sys.implementation.name == "cpython" and sys.flags.isolated == 1
            and sys.flags.no_site == 1 and sys.dont_write_bytecode
            and sys.flags.optimize == 0, "actual CPython3.12 -I-S-B controller")
    repository, scope = Path(repository).resolve(strict=True), Path(scope).resolve(strict=True)
    P = module(initial_read(repository / UTILITY["path"], UTILITY),
               repository / UTILITY["path"], "main4396_original_workflow_utilities")
    custody = P.Custody()
    context = {key: os.environ[key] for key in FIELDS}
    require(all(type(value) is str and value for value in context.values())
            and context["GITHUB_ACTIONS"] == "true"
            and context["GITHUB_REPOSITORY"] == "TrillionniumFoundation/HeptaTorch"
            and context["GITHUB_JOB"] == JOB and context["RUNNER_OS"] == "Linux"
            and platform.machine() == "x86_64"
            and repository == Path(context["GITHUB_WORKSPACE"]) / CURRENT
            and Path.cwd() == repository
            and scope == Path(context["GITHUB_WORKSPACE"]) /
                (JOB + "-" + context["GITHUB_RUN_ID"] + "-" + context["GITHUB_RUN_ATTEMPT"]),
            "all actual job fields, x86_64 and exact physical roots")
    require(custody.read(repository / ".git/HEAD") == (context["GITHUB_SHA"] + "\n").encode(),
            "actual detached current checkout")
    require(P.same(P.decode(custody.read(scope / "current-job.json")), context),
            "complete actual preflight job context")
    path = Path(input_path).resolve(strict=True)
    require(path == repository / PREFIX / "workflow-input.json", "fixed workflow input path")
    raw = custody.read(path, limit=2 << 20)
    require(P.identity(raw)["sha256"] == input_sha256, "whole workflow input SHA")
    W = P.decode(raw)
    require(W["schema"] == SCHEMA and W["job"] == JOB and W["profile"] == SOURCE_PROFILE
            and W["build_driver_variant"] == DRIVER_VARIANT
            and P.same(W["programs"]["cold"], COLD)
            and P.same(W["inputs"]["cold"], COLD_INPUT)
            and P.same(W["programs"]["utilities"], UTILITY),
            "exact current4395 controller bindings")
    require(P.same(W["phase_seconds"], {"run":10262, "read":600})
            and W["controller_seconds"] == 11162 and W["job_minutes"] == 227
            and W["execution_step_minutes"] == 189 and W["console_bytes"] == 2 << 20,
            "fixed explicit composition budget and original console cap")
    names = [pin["path"] for pin in W["files"]]
    require(names == sorted(set(names)) and len(names) == W["file_count"]
            and sum(pin["bytes"] for pin in W["files"]) == W["full_file_bytes"],
            "whole runtime census")
    bodies, count = {}, 0
    for pin in W["files"]:
        target = P.relative(repository, pin["path"])
        body = custody.read(target, pin, 64 << 20)
        bodies[pin["path"]] = body
        if pin["path"].endswith(".py"):
            compile(body, str(target), "exec", dont_inherit=True, optimize=0)
            count += 1
    require(count == W["python_count"], "all complete runtime Python compiled")
    own = W["programs"]["workflow"]
    require(repository / own["path"] == Path(__file__).resolve(strict=True)
            and bodies[own["path"]] == custody.read(Path(__file__).resolve(), own),
            "whole executing workflow")
    I = P.decode(bodies[COLD_INPUT["path"]])
    require(P.same(W["retained_files"], I["retained_files"])
            and W["retained_commit"] == I["retained_commit"]
            and W["retained_tree"] == I["retained_tree"]
            and all(P.same(next(pin for pin in W["files"] if pin["path"] == old["path"]), old)
                    for old in I["files"]), "entire cold closure and retained68 preserved")
    retained = Path(context["GITHUB_WORKSPACE"]) / RETAINED
    require(custody.read(retained / ".git/HEAD") == (W["retained_commit"] + "\n").encode(),
            "exact detached retained checkout")
    for pin in W["retained_files"]:
        custody.read(P.relative(retained, pin["path"]), pin, 64 << 20)
    S = module(bodies[W["programs"]["supervisor"]["path"]],
               repository / W["programs"]["supervisor"]["path"], "main4396_inner_supervisor")
    O = module(bodies[W["programs"]["parent_supervisor"]["path"]],
               repository / W["programs"]["parent_supervisor"]["path"], "main4396_parent_supervisor")
    interpreter = Path(sys.executable).resolve(strict=True)
    custody.read(interpreter)
    return repository, retained, scope, P, S, O, W, I, custody, bodies, context, str(interpreter)


def child_command(state, mode):
    repository, retained, scope, P, S, O, W, I, custody, bodies, context, interpreter = state
    return [interpreter, "-I", "-S", "-B", str(repository / COLD["path"]),
            "--mode", mode, "--repository", str(repository),
            "--input", str(repository / COLD_INPUT["path"]),
            "--input-sha256", COLD_INPUT["sha256"],
            "--retained-root", str(retained), "--output", str(scope / "build")]

def complete_result(state, label):
    repository, retained, scope, P, S, O, W, I, custody, bodies, context, interpreter = state
    phase = scope / ("phase-" + label)
    row = P.decode(custody.read(phase / "runner.stdout", limit=64 << 20))
    require(row["status"] == "PASS_COMPLETE_STOPPED_MAIN4396_OBSERVING_TWO_COLD_READBACK"
            and row["functions"] == 4396 and row["units"] == 64
            and row["products_per_build"] == 68 and row["numerical_qualification"] is False
            and row["linked_HIA_image_executed"] is False,
            "whole exact cold run/read stdout")
    path = scope / "build/REPORT.json"
    require(row["report"]["path"] == str(path), "same physical complete cold report")
    complete = custody.read(path, row["report"], 64 << 20)
    value = P.decode(complete)
    require(value["schema"] == "heptatorch.main4396-observing-two-cold.report.v1"
            and value["status"] == "PASS_COMPLETE_MAIN4396_OBSERVING_SOURCE_AND_TWO_COLD_ONLY"
            and value["profile"] == SOURCE_PROFILE
            and value["build_driver_variant"] == DRIVER_VARIANT
            and value["functions"] == 4396 and value["blocks"] == 44831
            and value["instructions"] == 208993 and value["units"] == 64
            and value["tools_per_build"] == 65 and value["products_per_build"] == 68
            and value["original_unchanged_objects"] == 25
            and value["actual_external_relocations_per_build"] == 24247
            and value["all68_products_equal"] is True
            and value["cold_build_executed"] is True
            and value["linked_HIA_image_executed"] is False
            and value["public_client_merge_complete"] is True
            and value["complete_merged_client14"] is True
            and value["complete_SOURCE_chain"] is True
            and value["numerical_qualification"] is False
            and value["Torch_executed"] is False
            and value["historical_qualification_transferred"] is False,
            "complete actual4396 result and no numerical qualification")
    require(P.same(value["all14_limits"], I["limits"]) and value["retained68_complete"] is True,
            "all original build limits retained")
    source = value["source"]
    admission = source["observing_SOURCE_admission"]
    materializer_input = P.decode(bodies[I["materializer_input"]["path"]])
    require(source["build_driver_variant"] == DRIVER_VARIANT
            and admission["status"] == "PASS_COMPLETE_STOPPED_OBSERVING_BUILDER_SOURCE_READBACK"
            and admission["profile"] == SOURCE_PROFILE
            and admission["build_driver_variant"] == DRIVER_VARIANT
            and source["source_root"] == admission["source_root"]
                == str(scope / "build/observing-source/source82")
            and admission["client_root"] == str(scope / "build/conv/client14")
            and P.same(source["original_SOURCE_state"], admission["original_source_state"])
            and P.same(source["source82"], materializer_input["source82_after"])
            and P.same(source["original_SOURCE_state"]["source82"],
                       materializer_input["source82_before"])
            and P.same(source["complete_merged_client14"], materializer_input["client14"])
            and P.same(admission["whole_client14"], materializer_input["client14"])
            and len(source["source82"]) == 82
            and len(source["complete_merged_client14"]) == 14
            and len(source["original_object_names"]) == 25,
            "complete separate frozen and observing SOURCE domains")
    admission_path = scope / "build/observing-source/SOURCE-ADMISSION.json"
    require(admission["report"]["fact"]["path"] == str(admission_path),
            "same physical complete observing admission")
    admission_raw = custody.read(admission_path, admission["report"]["fact"]["identity"], 64 << 20)
    admission_value = admission["report"]["value"]
    require(P.same(custody.files[str(admission_path)], admission["report"]["fact"])
            and admission_raw == P.encode(admission_value)
            and P.same(P.decode(admission_raw), admission_value)
            and admission_value["schema"] == "heptatorch.main64-object-layout.source-admission.v1"
            and admission_value["status"] == "PASS_COMPLETE_OBSERVING_BUILDER_SOURCE_ONLY"
            and admission_value["build_driver_variant"] == DRIVER_VARIANT
            and admission_value["original_source_root"] == str(scope / "build/conv/source82")
            and admission_value["observing_source_root"] == str(scope / "build/observing-source/source82")
            and P.same(admission_value["original14_limits"], I["limits"])
            and admission["source_only"] is True
            and admission["compiler_executed"] is False
            and admission["linker_executed"] is False
            and admission["native_executed"] is False
            and admission["Torch_executed"] is False
            and admission["numerical_qualification"] is False
            and admission["compatibility_qualification"] is False
            and admission["qualification_transferred"] is False
            and admission["original_Q_modified"] is False,
            "entire saved admission bytes and unchanged qualification boundary")
    custody.stable()
    return dict(report=dict(path=str(path), **P.identity(complete)), value=value)


def run_workflow(state):
    repository, retained, scope, P, S, O, W, I, custody, bodies, context, interpreter = state
    phase, rows = "run", []
    report = dict(schema="heptatorch.main4396-observing-two-cold.workflow-report.v1",
                  status="FAIL", job_context=context, phases=rows, numerical_qualification=False,
                  linked_HIA_image_executed=False, default_profile_promoted=False)
    try:
        reports = []
        for phase in ("run", "read"):
            observed = P.run_process(P.api(), custody, S, child_command(state, phase),
                scope / ("phase-" + phase), W["phase_seconds"][phase],
                repository, {0,1}, False)
            rows.append(dict(label=phase, complete_original_supervisor=observed))
            require(observed["value"]["exit_code"] == 0
                    and observed["value"]["stderr_bytes"] == 0,
                    "original cold child success with complete stopped streams")
            reports.append(complete_result(state, phase))
        require(P.same(reports[0], reports[1]), "entire run/read results equal after both stops")
        report.update(status=STATUS, complete_cold_report=reports[1]["report"],
                      all_original_phases_completed=True)
        custody.stable()
    except BaseException as error:
        report["error"] = dict(phase=phase, type=type(error).__name__, message=str(error),
                              traceback=traceback.format_exc())
    P.put_report(scope / "workflow-report.json", report)
    return report


def supervise_workflow(state, input_path, input_sha256):
    repository, retained, scope, P, S, O, W, I, custody, bodies, context, interpreter = state
    directory = scope / "controller-parent"
    directory.mkdir(mode=0o700)
    argv = [interpreter, "-I", "-S", "-B", str(repository / W["programs"]["workflow"]["path"]),
            "--mode", "run", "--repository", str(repository), "--input", str(input_path),
            "--input-sha256", input_sha256, "--scope", str(scope)]
    result = dict(schema="heptatorch.main4396-observing-two-cold.stopped-workflow.v1",
                  status="FAIL", numerical_qualification=False, linked_HIA_image_executed=False)
    try:
        returned = O.execute(argv, directory, 11162, cwd=repository,
                             mirror_stderr=False, mirror_stdout=False)
        complete = P.stopped(P.api(), custody, O, directory, argv, 11162,
                             returned, {0,1}, False)
        result["complete_controller_supervisor"] = complete
        raw = custody.read(scope / "workflow-report.json", limit=64 << 20)
        value = P.decode(raw)
        result["complete_workflow_report"] = dict(path=str(scope / "workflow-report.json"),
                                                  **P.identity(raw))
        require(returned["exit_code"] == 0 and returned["stderr_bytes"] == 0
                and value["status"] == STATUS, "complete successful original controller")
        result.update(status=STATUS, source_cold_only=True)
    except BaseException as error:
        result["error"] = dict(type=type(error).__name__, message=str(error),
                              traceback=traceback.format_exc())
    P.put_report(scope / "workflow-summary.json", result)
    return result


def retain_failed_tool(state):
    repository, retained, scope, P, S, O, W, I, custody, bodies, context, interpreter = state
    rows = []
    for label in ("cold-a", "cold-b"):
        root = scope / "build" / label / "native"
        path = root / "build.json"
        if not path.exists():
            continue
        raw = custody.read(path, limit=4 << 20)
        value = P.decode(raw)
        row = dict(label=label, report=dict(path=str(path), **P.identity(raw)),
                   status=value["status"])
        failed = [item for item in value.get("processes", [])
                  if item.get("exit_code") != 0 or item.get("timed_out")]
        if failed:
            item = failed[-1]
            row["last_failed_original_process"] = item
            row["streams"] = {}
            for role, name in (("stderr", item["name"] + ".stderr"),
                               ("stdout", "link.stdout" if item["name"] == "link"
                                else item["name"] + ".o")):
                actual = root / name
                if actual.exists():
                    body = custody.read(actual, limit=64 << 20)
                    row["streams"][role] = dict(path=str(actual), **P.identity(body))
                    target = scope / (label + "-failed-tool." + role)
                    require(not target.exists(), "fresh complete failed-stream retention")
                    P.put(target, body)
        rows.append(row)
    observing = []
    summary = scope / "workflow-summary.json"
    completed = summary.exists() and P.decode(custody.read(summary, limit=64 << 20))["status"] == STATUS
    for name in ("SOURCE-ADMISSION.json", "FAILURE.json"):
        path = scope / "build/observing-source" / name
        if not path.exists():
            observing.append(dict(path=str(path), state="MISSING", qualification=False))
            continue
        raw = custody.read(path, limit=64 << 20)
        value = P.decode(raw)
        require(raw == P.encode(value), "entire canonical observing SOURCE evidence")
        row = dict(path=str(path), state="COMPLETE", identity=P.identity(raw),
                   original_file_retained=True, qualification=False)
        if completed and name == "SOURCE-ADMISSION.json":
            row["complete_value_in_successful_cold_report"] = True
        else:
            row["value"] = value
        observing.append(row)
    P.put_report(scope / "failed-tool-retention.json",
        dict(schema="heptatorch.main4396-observing-failed-tool-retention.v1", records=rows,
             observing_SOURCE_evidence=observing,
             original_failures_preserved=True, numerical_qualification=False))


def seal_common_report(state):
    repository, retained, scope, P, S, O, W, I, custody, bodies, context, interpreter = state
    raw = custody.read(scope / "build/REPORT.json", limit=64 << 20)
    body = gzip.compress(raw, compresslevel=9, mtime=0)
    P.put(scope / "complete-cold-report.json.gz", body)
    actual = custody.read(scope / "complete-cold-report.json.gz", limit=64 << 20)
    require(gzip.decompress(actual) == raw, "whole common-report gzip inverse")
    P.put_report(scope / "complete-cold-report-encoding.json",
        dict(schema="heptatorch.main4396-complete-report-encoding.v1",
             original=dict(path=str(scope / "build/REPORT.json"), **P.identity(raw)),
             compressed=dict(path=str(scope / "complete-cold-report.json.gz"), **P.identity(body)),
             complete_decompressed_body_equal=True, original_file_retained=True,
             partial_payload_is_not_complete=True))


def emit_workflow(state):
    repository, retained, scope, P, S, O, W, I, custody, bodies, context, interpreter = state
    stop_error = None
    root_receipt = scope / "controller-parent/runner.json"
    if root_receipt.exists():
        try:
            saved = P.decode(custody.read(root_receipt, limit=4 << 20))
            P.stopped(P.api(), custody, O, root_receipt.parent, saved["argv"], 11162,
                      saved, {0,1}, False)
        except BaseException as error:
            stop_error = error
            P.put_report(scope / "emission-stop-error.json",
                dict(type=type(error).__name__, message=str(error),
                     traceback=traceback.format_exc(), qualification=False))
    try:
        retain_failed_tool(state)
    except BaseException as error:
        P.put_report(scope / "failed-tool-retention-error.json",
            dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
        if stop_error is None:
            stop_error = error
    success = False
    if (scope / "workflow-summary.json").exists():
        success = P.decode(custody.read(scope / "workflow-summary.json",
                                       limit=64 << 20))["status"] == STATUS
    if success and stop_error is None:
        seal_common_report(state)
    E = module(bodies[W["programs"]["emitter"]["path"]],
               repository / W["programs"]["emitter"]["path"], "main4396_complete_emitter")
    require(E.LIMIT == W["console_bytes"] == 2 << 20, "original single2MiB console limit")
    E.ROLE_PRIORITY = {name:index for index,name in enumerate(W["priority_roles"])}
    roles = [(row["role"], row["path"]) for row in W["emission_roles"]]
    result = E.emit_complete_or_index(scope, roles, sys.stdout.buffer)
    P.put_report(scope / "emission-index.json", result)
    if stop_error is not None:
        raise stop_error
    if success:
        modes = {row["role"]:row["mode"] for row in result["entries"]}
        require(all(modes.get(role) == "complete" for role in W["required_success_whole_roles"]),
                "successful cold workflow requires all selected complete evidence bodies")
    return result


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--mode", choices=("run", "supervise", "emit"), required=True)
    for name in ("repository", "input", "input-sha256", "scope"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    state = setup(args.repository, args.input, args.input_sha256, args.scope)
    if args.mode == "emit":
        emit_workflow(state)
        return 0
    result = (run_workflow(state) if args.mode == "run" else
              supervise_workflow(state, Path(args.input).resolve(strict=True), args.input_sha256))
    sys.stdout.buffer.write(state[3].encode(dict(status=result["status"],
                                                numerical_qualification=False)))
    return 0 if result["status"] == STATUS else 1


if __name__ == "__main__":
    raise SystemExit(main())
