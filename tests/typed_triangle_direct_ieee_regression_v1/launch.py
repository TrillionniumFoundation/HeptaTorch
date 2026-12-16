#!/usr/bin/env python3
"""Supervise the complete194 native sessions, pure replay, explicit domain refusals and original-limit resources."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_PATH = HERE / "native_admission.py"
_RAW = _PATH.read_bytes()
if hashlib.sha256(_RAW).hexdigest() != "800e11443227bca5ffbf0a8499be0d92b5cf565b3449c322b58d448fe3998ecb":
    raise ValueError("whole typed2440 source and process admission")
_SPEC = importlib.util.spec_from_file_location("typed3104_complete_supervision_admission", _PATH)
admission = importlib.util.module_from_spec(_SPEC)
exec(compile(_RAW, str(_PATH), "exec", dont_inherit=True, optimize=0), admission.__dict__)
if _PATH.read_bytes() != _RAW:
    raise ValueError("whole supervision admission changed during import")
need = admission.need


def stages(binary, candidate, reference, output):
    common = ["--binary", str(binary), "--candidate", str(candidate)]
    rows = [
        ("native", "native.py", [*common, "--reference", str(reference), "--output", str(output / "native")], 7200),
        ("replay", "replay.py", [*common, "--reference", str(reference), "--native", str(output / "native"),
                                "--output", str(output / "replay")], 7200),
        ("negative-native", "negative.py", ["--mode", "native", *common, "--output", str(output / "negative-native")], 600),
        ("negative-replay", "negative.py", ["--mode", "replay", *common, "--native", str(output / "negative-native"),
                                           "--output", str(output / "negative-replay")], 600),
        ("resources-native", "resources.py", ["--mode", "native", *common, "--reference", str(reference),
                                              "--output", str(output / "resources-native")], 1800),
        ("resources-replay", "resources.py", ["--mode", "replay", *common, "--reference", str(reference),
                                              "--native", str(output / "resources-native"),
                                              "--output", str(output / "resources-replay")], 1800),
    ]
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "candidate", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "host Python -I -S -B")
    binary, candidate, reference = [getattr(args, name).resolve(strict=True)
                                    for name in ("binary", "candidate", "reference")]
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    (output / "processes").mkdir(parents=False, exist_ok=False)
    inputs = admission.reference.Inputs()
    build = admission.bind(binary, candidate)
    sources = admission.source_inventory(inputs)
    process_path = ROOT / "tests/current_runtime_process.py"
    supervisor = admission.load(process_path, "typed3104_unchanged_complete_process_supervisor",
        admission.reference.ORIGINAL_PINS[process_path.relative_to(ROOT).as_posix()])
    planned = stages(binary, candidate, reference, output)
    report = dict(schema="heptatorch.typed-triangle60011-v2.supervised-complete-native.v1",
        status="RUNNING", build=build, sources=sources, planned_stages=len(planned), stages=[],
        full_pytorch_rewrite_complete=False, old_native_qualification_transferred=False,
        private_reference_and_final_qualification_required=True)
    try:
        for name, file, argv, timeout in planned:
            full = [sys.executable, "-I", "-S", "-B", str(HERE / file), *argv]
            directory = output / "processes" / name
            directory.mkdir(parents=False, exist_ok=False)
            receipt = supervisor.execute(full, directory, timeout, cwd=ROOT)
            complete = admission.reference.completed(receipt, directory, inputs)
            need(receipt["argv"] == full, "actual supervised complete original entry and exact arguments")
            result_path = output / name / "report.json"
            result = inputs.json(result_path)
            report["stages"].append(dict(name=name, argv=full, timeout_seconds=timeout,
                receipt=complete, result=admission.reference.byte_identity(inputs.read(result_path)),
                actual_status=result["status"], actual_pid=receipt["pid"]))
            print(admission.canonical(dict(stage=name, status=result["status"], completed=len(report["stages"]),
                                            planned=len(planned))), flush=True)
        report["post_execution_build"] = admission.bind(binary, candidate)
        need(report["post_execution_build"] == build and admission.source_inventory(inputs) == sources,
             "entire actual current source/cold/ELF and all producers unchanged")
        report.update(status="PASS_SUPERVISED_COMPLETE_DIRECT_IEEE2462_TYPED3104_AND_AUXILIARIES",
                      all_inputs_unchanged=True, complete_inputs=inputs.recheck())
    except BaseException as exc:
        report.update(status="FAIL_SUPERVISED_DIRECT_IEEE2462_TYPED3104",
                      exception_type=type(exc).__name__, message=str(exc), traceback=traceback.format_exc())
        raise
    finally:
        admission.reference.dump(output / "report.json", report)
    print(admission.canonical(dict(status=report["status"], stages=len(report["stages"]),
                                    private_reference_and_final_qualification_required=True)))


if __name__ == "__main__":
    main()
