#!/usr/bin/env python3
"""Run the new build and unchanged process-supervised native/reference gates."""
import argparse
import json
import sys
import traceback
import hashlib
from pathlib import Path
import types
HERE = Path(__file__).resolve().parent
_common = (HERE / "common.py").read_bytes()
if hashlib.sha256(_common).hexdigest() != "8657e7c114301d78d996a84d1c1818d910703900ec2f27759a544279a21e3a3a":
    raise ValueError("complete state-copy common source")
C = types.ModuleType("state_copy_common")
C.__file__ = str(HERE / "common.py")
exec(compile(_common, C.__file__, "exec", dont_inherit=True, optimize=0), C.__dict__)


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--contract-sha256", required=True)
    for name in ("source", "compiler", "session-linker", "runtime-linker",
                 "runtime-tool-report", "reference-python", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    inputs = C.Inputs()
    spec = C.contract(a.contract_sha256, inputs)
    C.need(spec["native_execution_enabled"] is True
           and spec["actual_source_qualification"] is not None,
           "new native gate remains disabled until complete actual SOURCE admission")
    for name, pin in spec["local_inputs"].items():
        inputs.bind(C.relative(HERE, name), pin)
    for pin in spec["reference_inputs"].values():
        inputs.bind(C.relative(C.ROOT, pin["path"]), pin)
    supervisor_pin = spec["dependencies"]["supervisor"]
    S = inputs.module(C.relative(C.ROOT, supervisor_pin["path"]), supervisor_pin,
                      "state_copy_original_process_supervisor")
    out = a.output.absolute()
    C.need(out.resolve() == out and not out.exists(), "fresh complete native gate output")
    out.mkdir(parents=True)
    report = {"schema": "heptatorch.optimizer3924.typed-state.lowlevel-actual-gate.v1", "status": "FAIL",
              "candidate_source": spec["candidate_source"], "processes": [], "results": {},
              "full_copy_or_load_state_dict": False, "Module_integration": False, "Optimizer_integration": False,
              "historical_image_qualification_transferred": False}

    def phase(label, script, options, timeout, result):
        directory = out / "processes" / label
        directory.mkdir(parents=True, exist_ok=False)
        argv = [sys.executable, "-I", "-S", "-B", str(script),
                "--contract-sha256", a.contract_sha256, *map(str, options)]
        try:
            receipt = S.execute(argv, directory, timeout, cwd=C.ROOT)
        finally:
            path = directory / "runner.json"
            if path.is_file():
                report["processes"].append({"label": label,
                    "complete_receipt": C.decode(inputs.bind(path))})
                C.write(directory / "checkpoint.json", report)
        C.need(receipt["started"] is True and receipt["exit_code"] == 0
               and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
               and not receipt["forced_cleanup"] and not receipt.get("timed_out")
               and not receipt.get("execution_error") and not receipt["cleanup_errors"]
               and not receipt["running_descendants_after_cleanup"]
               and not receipt["terminated_process_groups"],
               "original exact process-tree cleanup and complete EOF: " + label)
        for channel in ("stdout", "stderr"):
            raw = inputs.bind(directory / ("runner." + channel), receipt[channel + "_sha256"])
            C.need(len(raw) == receipt[channel + "_bytes"], "whole actual supervisor stream")
            if channel == "stderr":
                C.need(raw == b"", "strict clean actual process stderr")
        value = C.decode(inputs.bind(result))
        report["results"][label] = value
        return value

    try:
        build = out / "build"
        built = phase("build", HERE / "build.py", [
            "--source", a.source, "--compiler", a.compiler,
            "--session-linker", a.session_linker, "--runtime-linker", a.runtime_linker,
            "--runtime-tool-report", a.runtime_tool_report, "--output", build],
            1800, build / "result.json")
        C.need(built["status"] == "PASS_OPTIMIZER_TYPED3924_TWO_COLD_AND_OWNED_ENTRY_PREPARATION",
               "complete fresh native build")
        for side in ("a", "b"):
            result = phase("application-" + side, HERE / "run.py",
                ["--build", build, "--side", side, "--output", out / side],
                600, out / side / "report.json")
            C.need(result["status"] == "PASS_STATE_COPY_NATIVE55_ONLY"
                   and result["native"] == built["image"], "complete new same-image55 native cases")
        owned = phase("owned-entry", HERE / "owned_entry.py",
            ["--build", build, "--output", out / "owned-entry"],
            600, out / "owned-entry/report.json")
        C.need(owned["status"] == "PASS_STATE_COPY_ORIGINAL_OWNED_ENTRY17_ONLY",
               "complete original owned-entry atomic/refusal cases")
        reference_root = out / "reference-join"
        reference = phase("reference", HERE / "state_copy_join.py",
            ["--python", a.reference_python, "--native-a", out / "a", "--native-b", out / "b",
             "--output", reference_root], 600, reference_root / "report.json")
        C.need(reference["status"] == "PASS_STATE_COPY_NATIVE_AND_PINNED_REFERENCE_SUBSET_ONLY",
               "whole actual pinned-reference custody and82 exact common comparisons")
        report.update(status="PASS_OPTIMIZER_TYPED3924_LOWLEVEL_NATIVE_GATE_ONLY",
            actual_two_cold_processes=130, actual_probe_preparation_processes=2,
            actual_application_sessions=110, actual_owned_entry_seed_sessions=2,
            actual_owned_entry_processes=17, actual_reference_processes=1,
            actual_outer_supervised_phases=5, complete_inputs_after=inputs.recheck())
    except BaseException:
        report["error"] = traceback.format_exc()
        raise
    finally:
        report["complete_inputs"] = inputs.rows
        C.write(out / "report.json", report)
        population = {}
        for path in sorted(out.rglob("*")):
            C.need(not path.is_symlink() and (path.is_dir() or path.is_file()),
                   "entire regular native gate output tree")
            if path.is_file():
                unused, fact = C.regular(path)
                population[path.relative_to(out).as_posix()] = fact
        C.write(out / "custody.json", {"schema": "heptatorch.state-copy60200.complete-custody.v1",
            "self_exclusions": ["custody.json"], "complete_files": population,
            "files": len(population), "bytes": sum(row["identity"]["bytes"] for row in population.values())})
    print(json.dumps({"status": report["status"], "image": built["image"]}, sort_keys=True))


if __name__ == "__main__":
    main()
