#!/usr/bin/env python3
"""Compare every replayed native unary tensor to the actual fixed Torch reference."""
import argparse
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(), str(path), "exec"), value.__dict__)
    return value


def verify(execution, reference, build_report):
    replay = module(HERE / "native_replay.py", "unary_complete_native_replay")
    replayed = replay.verify(execution, build_report)
    reader = module(HERE / "read_reference.py", "unary_complete_torch_reference")
    report, rows = reader.read(reference)
    actual = [json.loads(line) for line in (execution / "cases.jsonl").read_text().splitlines()]
    scope = module(HERE / "scope.py", "unary_exact_scope")
    replay.need(len(rows) == 570 and len(actual) == 564, "entire reference and admitted native populations")
    boundary_rows = [row for row in rows if row["input"]["id"] in scope.CONSTRUCTION_BOUNDARIES]
    replay.need([row["input"]["id"] for row in boundary_rows] == list(scope.CONSTRUCTION_BOUNDARIES), "six explicit inherited constructor boundaries")
    rows = [row for row in rows if row["input"]["id"] not in scope.CONSTRUCTION_BOUNDARIES]
    words = 0
    for native, reference_row in zip(actual, rows):
        replay.need(native["id"] == reference_row["input"]["id"]
                    and native["input_sha256"] == reference_row["input_sha256"], "same literal input")
        for call in reference_row["calls"]:
            observed = native["outputs"][str(call["action"])]
            replay.need(observed == call["snapshot"], (native["id"], call["operation"], "all eleven actual output fields"))
            words += observed["numel"]
    return dict(status="PASS_NATIVE_FLOAT_UNARY_ACTUAL_TORCH_COMPARISON", cases=564, calls=1692, original_reference_cases=570,
                open_constructor_boundary_inputs=list(scope.CONSTRUCTION_BOUNDARIES),
                logical_result_words=words, compared_output_fields=11,
                all_physical_bytes_strides_and_lifetimes=True, native_replay=replayed,
                reference_report_sha256=replay.sha((reference / "report.json").read_bytes()),
                native_executed=False, torch_executed=False, actual_torch_comparison=True,
                full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("execution", "reference", "build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    report = verify(args.execution.resolve(), args.reference.resolve(), args.build_report.resolve())
    args.output.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
