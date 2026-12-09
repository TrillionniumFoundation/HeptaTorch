#!/usr/bin/env python3
"""Run each complete new operator matrix against the same composed native image."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("suite", choices=("half-log", "leaky-relu-f32"))
    for name in ("repository", "parent-source", "build", "second-build", "predecessor-build",
                 "install-report", "output"):
        parser.add_argument("--" + name, type=lambda value: Path(value).absolute(), required=True)
    args = parser.parse_args()
    if sys.flags.optimize or not sys.flags.isolated:
        raise ValueError("unoptimized isolated Python is required")
    projection = load(HERE / "project.py", "extension_full_source_admission")
    directory = "half_log" if args.suite == "half-log" else "leaky_relu_f32"
    relative = directory + "/qualify.py"
    raw = projection.pinned(relative)
    path = projection.RUNTIME / relative
    # The observer source is executed unchanged. Only its explicit, already
    # supported source-admission callback is bound to the full union source.
    executed = raw
    derivation = None
    if args.suite == "half-log":
        import types
        executed = projection.pinned("canonical972_extensions/half_log_observer.py")
        derivation = projection.derivation("half_log_observer.py")
        inverse = executed
        for item in reversed(derivation["replacements"]):
            before, after = item["before"].encode(), item["after"].encode()
            projection.need(inverse.count(after) == item["count"], "exact full Half log metadata inverse")
            inverse = inverse.replace(after, before)
        projection.need(inverse == raw, "every complete original Half log observer byte retained")
        observer = types.ModuleType("canonical972_half_log_metadata_observer")
        observer.__file__ = str(path)
        sys.modules[observer.__name__] = observer
        exec(compile(executed, str(HERE / "half_log_observer.py"), "exec", dont_inherit=True, optimize=0), observer.__dict__)
    else:
        observer = load(path, "complete_extension_observer")
    before = projection.sha(raw)
    try:
        if args.suite == "half-log":
            args.minimal = False
            report = observer.run(args, source_admission=projection.verify)
            observer.save(args.output / "result.json", report)
            if report["status"] != "SCOPED_PASS" or report["different_cases"] != 0:
                raise ValueError("full Half log numerical matrix failed")
            count = report["case_count"]
        else:
            args.output.mkdir(parents=True, exist_ok=False)
            report = observer.run(args, source_admission=projection.verify)
            if report["status"] != "PASS":
                raise ValueError("full LeakyReLU numerical matrix failed")
            count = report["cases"]
        projection.need(projection.sha(path.read_bytes()) == before,
                        "original extension observer changed during execution")
        record = {"schema": "heptatorch.complete-extension-observer.v1", "suite": args.suite,
                  "observer": relative, "observer_sha256": before, "observer_source_unchanged": derivation is None,
                  "physical_original_source_unchanged": True, "executed_observer_sha256": projection.sha(executed),
                  "complete_object_metadata_derivation": derivation,
                  "complete_composed_source_admission_required": True,
                  "original_numerical_ownership_and_resource_checks_unchanged": True,
                  "cases": count, "source_sha256": report["source_sha256"],
                  "native_sha256": report["native_sha256"], "status": "PASS"}
        (args.output / "executed-observer.py").write_bytes(executed)
        (args.output / "extension-observer.json").write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")
        print(json.dumps(record, sort_keys=True))
    except BaseException:
        if args.output.is_dir():
            (args.output / "executed-observer.py").write_bytes(executed)
            (args.output / "object-metadata-derivation.json").write_text(json.dumps(derivation, indent=2, sort_keys=True) + "\n")
            (args.output / "integration-failure.json").write_text(json.dumps({
                "status": "FAIL", "traceback": traceback.format_exc(),
                "full_candidate_qualified": False}, indent=2, sort_keys=True) + "\n")
        raise


if __name__ == "__main__":
    main()
