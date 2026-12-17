#!/usr/bin/env python3
"""Execute the whole original physical reader, with explicit historical failure scope."""
import argparse
import json
from pathlib import Path
import stat
import sys
import traceback
sys.path.insert(0, str(Path(__file__).resolve().parent))
import binding as b
import derive


def census(root):
    rows = {}
    for path in sorted(root.rglob("*")):
        b.need(not path.is_symlink(), "no linked captured original entity")
        if path.is_file():
            rows[str(path.relative_to(root))] = dict(**b.identity(b.read(path)), mode=stat.S_IMODE(path.stat().st_mode))
        else:
            b.need(path.is_dir(), "only complete ordinary captured directories and files")
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--context", type=Path, required=True)
    parser.add_argument("--profile", choices=("original", "successor"), required=True)
    parser.add_argument("--execution", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    arguments = parser.parse_args()
    b.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "complete original predicates enabled without site effects")
    out = arguments.output.resolve();out.mkdir(parents=True, exist_ok=False)
    report = dict(schema="heptatorch.common2699.signbit97.physical-replay.v1", status="FAIL",
                  profile=arguments.profile, native_executed=False, Torch_executed=False)
    try:
        context = b.Context(arguments.context)
        inputs = b.Inputs()
        execution = arguments.execution.resolve(strict=True)
        recorded = json.loads(inputs.bind(arguments.manifest))
        b.need(recorded["root"] == str(execution) and recorded["files"] == census(execution),
               "entire captured population, including all reference provenance, before replay")
        gate, proof = derive.load(context, arguments.profile, retained=arguments.profile == "original")
        native = json.loads(inputs.bind(execution / "report.json"))
        original_inputs = gate.Inputs()
        result = gate.qualify(native, b.ROOT, context.build, b.sha(inputs.bind(context.build / "build.json")),
                              execution, original_inputs, False)
        b.need(recorded["files"] == census(execution), "every original entity unchanged after whole replay")
        inputs.recheck()
        report.update(status="PASS_ALL97_AND_ORIGINAL_EXPECTED4_FAILURE_REPLAY" if arguments.profile == "original"
                      else "PASS_ALL97_ASSIGNED_PROTOCOL_AND_COMPLETE_ORIGINAL_OWNER_REPLAY",
            source_sha256=b.SOURCE, native_sha256=b.IMAGE, original_qualification=result,
            derivation=proof, full_execution_file_count=len(recorded["files"]),
            full_execution_bytes=sum(x["bytes"] for x in recorded["files"].values()),
            original_inputs=original_inputs.records, checked_inputs=inputs.rows,
            all_original_numeric_owner_rollback_resource_and_reference_predicates_reexecuted=True)
    except BaseException as error:
        report["error"] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
    b.dump(out / "report.json", report)
    print(json.dumps({key: report.get(key) for key in ("status", "profile", "error")}))
    return 0 if report["status"].startswith("PASS_") else 1


if __name__ == "__main__":
    raise SystemExit(main())
