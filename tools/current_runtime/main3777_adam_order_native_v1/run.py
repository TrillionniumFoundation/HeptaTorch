"""Supervise fixed main3777 admission, two qualified streamed tools and two complete63-object native builds."""
import hashlib
from pathlib import Path
import sys
import types
HERE = Path(__file__).resolve().parent
_common_path = HERE / "common.py"
_common_raw = _common_path.read_bytes()
if hashlib.sha256(_common_raw).hexdigest() != "96c205a4f429e899aaa443382268402545cab978417b2686e16abcc0a4d70465":
    raise ValueError("whole fixed local common module changed")
common = types.ModuleType("public32_complete_common")
common.__file__ = str(_common_path)
exec(compile(_common_raw, str(_common_path), "exec", dont_inherit=True, optimize=0), common.__dict__)
if _common_path.read_bytes() != _common_raw:
    raise ValueError("common source changed during import")
need, identity, read, decode, save = common.need, common.identity, common.read, common.decode, common.save

import argparse
import os
import traceback

NORMAL = ("source", "linker-source", "toolchain", "streamed-a", "streamed-b", "linker-bind", "cold")
EXPECTED = {
    "source": ("admission/result.json", "PASS_MAIN3777_ADAM_ORDER_FROZEN63_SOURCE_ADMISSION_ONLY"),
    "linker-source": ("linker-source/result.json", "PASS_QUALIFIED_STREAMED_LINKER_CURRENT_SOURCE"),
    "toolchain": ("streamed-linker/toolchain/build.json", "PASS_NATIVE_TOOLCHAIN_BUILD_ONLY"),
    "streamed-a": ("streamed-linker/cold-a/build.json", "PASS_UNPINNED_OBJECT_STREAMED_IMAGE16_BUILD"),
    "streamed-b": ("streamed-linker/cold-b/build.json", "PASS_UNPINNED_OBJECT_STREAMED_IMAGE16_BUILD"),
    "linker-bind": ("linker-bind/result.json", "PASS_QUALIFIED_STREAMED_LINKER_DOUBLE_COLD_BUILD_ONLY"),
    "cold": ("cold/result.json", "PASS_EXACT_MAIN3777_ADAM_ORDER_STREAMED_LINKER_DOUBLE_COLD_BUILD_ONLY"),
    "custody": ("custody/result.json", "PASS_ATTEMPTED_TOOLCHAIN_INPUT_CUSTODY"),
}


def command(phase, root, base, upstream, contract):
    python = [sys.executable, "-I", "-S", "-B"]
    if phase in ("source", "linker-source", "linker-bind", "cold", "custody"):
        return python + [str(HERE / "stage.py"), "--phase", phase,
                         "--base", str(base), "--upstream", str(upstream), "--root", str(root)]
    stream_root = root / "streamed-linker"
    if phase == "toolchain":
        return python + [str(base / "tools/current_runtime/rankn_toolchain/bootstrap.py"),
            "--upstream", str(upstream), "--output", str(stream_root / "toolchain"),
            "--phase-timeout", str(contract["original_toolchain_phase_timeout_seconds"])]
    if phase in ("streamed-a", "streamed-b"):
        original = common.relative(common.ROOT, contract["streamed_gate_namespace"]) / "run.py"
        label = "cold-a" if phase == "streamed-a" else "cold-b"
        return python + [str(original), "--phase", label,
                         "--baseline", str(base), "--upstream", str(upstream), "--root", str(stream_root)]
    raise ValueError("unknown exact main3777 native integration phase")


def workflow_context():
    keys = ("GITHUB_REPOSITORY", "GITHUB_SHA", "GITHUB_REF", "GITHUB_RUN_ID",
            "GITHUB_RUN_ATTEMPT", "GITHUB_JOB", "GITHUB_WORKFLOW_REF")
    values = {key: os.environ[key] for key in keys if key in os.environ}
    need(values.get("GITHUB_REPOSITORY", "TrillionniumFoundation/HeptaTorch") ==
         "TrillionniumFoundation/HeptaTorch", "fixed official repository context when available")
    return values


def execute(phase, root, base, upstream, contract):
    if phase == "source":
        root.mkdir(parents=True, exist_ok=False)
    else:
        root.mkdir(parents=True, exist_ok=True)
    need(root.resolve(strict=True) == root, "canonical new actual evidence directory")
    registry_path = root / "run.json"
    if registry_path.exists():
        registry = decode(read(registry_path)[0])
        need(registry["schema"] == "heptatorch.main3777.qualified-streamed-linker.actual-native-build-run.v1"
             and registry["source"] == common.SOURCE and registry["context"] == workflow_context(),
             "same complete finite target and official run context")
    else:
        registry = dict(schema="heptatorch.main3777.qualified-streamed-linker.actual-native-build-run.v1", source=common.SOURCE,
            context=workflow_context(), phases=[], qualification="HOLD", runtime_qualified=False,
            full_pytorch_rewrite_complete=False, Torch_executed=False, application_executed=False)
    need(not any(row["phase"] == phase for row in registry["phases"]),
         "never overwrite an attempted phase or reuse its receipts")
    directory = root / "processes" / phase
    directory.mkdir(parents=True, exist_ok=False)
    row = dict(phase=phase, status="IN_PROGRESS", report_path=EXPECTED[phase][0],
               output_directory=str(directory), process_receipt=None)
    registry["phases"].append(row)
    save(registry_path, registry)
    inputs = None
    try:
        inputs = common.bind_inputs(base, contract)
        source = inputs.module(HERE / "source.py", "public32_run_original_stage_interfaces",
                               contract["local_inputs"]["source.py"])
        old, supervisor = source.originals(inputs, base, contract)
        workflow, workflow_fact = read(common.relative(common.ROOT, contract["workflow_path"]))
        if "complete_workflow" in registry:
            need(registry["complete_workflow"] == dict(identity=identity(workflow), file=workflow_fact),
                 "entire workflow source remains physically unchanged across actual stages")
        else:
            registry["complete_workflow"] = dict(identity=identity(workflow), file=workflow_fact)
        previous = {item["phase"]: item for item in registry["phases"] if item is not row}
        if phase in NORMAL:
            for required in NORMAL[:NORMAL.index(phase)]:
                need(required in previous and previous[required]["status"] == "PASS",
                     "all complete prior required stages passed: " + required)
                prior = previous[required]
                need(identity(read(root / prior["report_path"])[0]) == prior["complete_producer_report"],
                     "entire prior actual producer report remains unchanged")
                old.check_receipt(prior["process_receipt"], root / "processes" / required)
        argv = command(phase, root, base, upstream, contract)
        timeout = contract["outer_phase_timeout_seconds"]
        need(timeout == 1800 and contract["original_toolchain_phase_timeout_seconds"] == 600
             and contract["native_tool_timeout_seconds"] == 120,
             "unchanged original controller, toolchain-phase and native-tool budgets")
        row.update(argv=argv, cwd=str(base), timeout_seconds=timeout,
                   controller_environment_from_fixed_supervisor=dict(PATH=os.defpath, LANG="C.UTF-8", LC_ALL="C.UTF-8"))
        save(registry_path, registry)
        receipt = supervisor.execute(argv, directory, timeout, cwd=base)
        row["process_receipt"] = receipt
        save(registry_path, registry)
        old.check_receipt(receipt, directory)
        need(receipt["argv"] == argv and receipt["timeout_seconds"] == timeout,
             "complete actual original-supervisor command and preserved timeout")
        report_raw = read(root / EXPECTED[phase][0])[0]
        produced = decode(report_raw)
        need(produced["status"] == EXPECTED[phase][1], "complete actual stage producer conclusion")
        need(read(common.relative(common.ROOT, contract["workflow_path"])) == (workflow, workflow_fact),
             "workflow source unchanged while actual stage ran")
        row.update(status="PASS", complete_producer_report=identity(report_raw),
                   producer_status=produced["status"], complete_fixed_inputs=inputs.finish(),
                   all_fixed_inputs_unchanged=True)
        return row
    except BaseException as error:
        if (directory / "runner.json").is_file():
            row["process_receipt"] = decode(read(directory / "runner.json")[0])
        row.update(status="FAIL", execution_error=dict(type=type(error).__name__, message=str(error)))
        common.write_new(directory / "controller-failure.txt", traceback.format_exc().encode())
        raise
    finally:
        passed = {item["phase"] for item in registry["phases"] if item["status"] == "PASS"}
        registry["status"] = ("PASS_COMPLETE_MAIN3777_ADAM_ORDER_QUALIFIED_STREAMED_LINKER_DOUBLE_COLD_BUILD_ONLY"
                              if set(NORMAL) <= passed else "INCOMPLETE_OR_FAILED")
        registry["earlier_failure_conclusions_changed"] = False
        registry["failed_phases"] = [item["phase"] for item in registry["phases"] if item["status"] == "FAIL"]
        save(registry_path, registry)


def main():
    common.environment()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phase", choices=NORMAL + ("custody",), required=True)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument("--upstream", type=Path, required=True)
    args = parser.parse_args()
    root, base, upstream = args.root.absolute(), args.base.absolute(), args.upstream.absolute()
    need(base.resolve(strict=True) == base and upstream.resolve(strict=True) == upstream,
         "canonical fixed original native baseline and upstream checkout")
    result = execute(args.phase, root, base, upstream, decode(read(HERE / "contract.json")[0]))
    print(common.canonical({key: result[key] for key in
        ("phase", "status", "producer_status", "complete_producer_report")}), flush=True)


if __name__ == "__main__":
    main()
