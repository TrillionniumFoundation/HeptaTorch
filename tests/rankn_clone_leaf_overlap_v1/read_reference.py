#!/usr/bin/env python3
"""Read every full300 actual observation and immutable installation receipt."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)

    def audit(event, values):
        if event in ("subprocess.Popen", "os.fork", "os.posix_spawn", "os.exec", "os.execve"):
            raise RuntimeError("complete reference readback starts no child process")
        if event == "import" and str(values[0]).split(".")[0] in ("torch", "numpy"):
            raise RuntimeError("complete reference readback imports neither Torch nor NumPy")

    sys.addaudithook(audit)
    started = time.monotonic()
    report = dict(status="FAIL_COMPLETE300_REFERENCE_READBACK_PRESERVED", native_executed=False,
                  Torch_executed=False, native_qualification_granted=False)
    try:
        gate = load(HERE / "run.py", "clone_overlap_complete300_actual_reference_reader")
        paths = gate.source_paths()
        missing = [path for path in paths if not path.exists()]
        gate.need(missing in ([], [HERE / "execution-lock.json"]),
                  "only an as-yet unobserved native execution lock may be absent from a reference-only read")
        paths = sorted(set([path for path in paths if path.exists()] + [Path(__file__).resolve()]))
        source_pins = {str(path.relative_to(ROOT)): gate.identity(path) for path in paths}
        for path in paths:
            target = output / "producer" / path.relative_to(ROOT)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(path.read_bytes())

        def census():
            return {str(path.relative_to(args.reference)): gate.identity(path)
                    for path in sorted(args.reference.rglob("*")) if path.is_file()}

        before = census()
        rows, actual, original = gate.read_reference(args.reference.absolute())
        installation = load(ROOT / "tests/rankn_typed_classify_v1/installation_readback.py",
                            "clone_overlap_original_complete_immutable_installation_readback")
        installed = installation.read(args.reference, original)
        gate.need(len(rows) == len(actual) == 300 and sum(value["calls"] for value in actual) == 1500
                  and sum(len(value["backward"]) for value in actual) == 1200,
                  "all300 clones and1200 backward observations in exact fixed order")
        versions = sorted({tuple(step["after"]["leaf_gradient"]["version"]
                                 for step in value["backward"]) for value in actual})
        warnings = sum(len(step["warnings"]) for value in actual for step in value["backward"])
        gate.need(source_pins == {str(path.relative_to(ROOT)): gate.identity(path) for path in paths}
                  and before == census(), "every complete reference and producer byte unchanged")
        report.update(status="PASS_COMPLETE300_ACTUAL_REFERENCE_AND_INSTALLATION_READBACK", cases=300,
                      calls=1500, clone_calls=300, backward_calls=1200,
                      actual_backward_gradient_version_sequences=versions, actual_backward_warning_records=warnings,
                      reference_report=gate.identity(args.reference / "report.json"),
                      reference_files=before, complete_source_files=source_pins,
                      unobserved_native_lock_not_needed=[str(path) for path in missing],
                      complete_original_driver_inverse=gate.DERIVATION,
                      complete_original_collector_inverse=original["complete_original_probe_collector_inverse"],
                      complete_immutable_installation=installed, fixed_population_sha256=original["cases_sha256"],
                      coverage=gate.cases.coverage(rows), complete_observation_gzip_EOF=True,
                      every_original_observe_numeric_graph_and_warning_predicate_preserved=True)
    except BaseException:
        report["traceback"] = traceback.format_exc()
        raise
    finally:
        report["elapsed_seconds"] = time.monotonic() - started
        (output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "cases", "calls", "clone_calls", "backward_calls")}, sort_keys=True))


if __name__ == "__main__":
    main()
