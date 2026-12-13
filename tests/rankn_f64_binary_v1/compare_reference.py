#!/usr/bin/env python3
"""Join complete native physical replay to independently checked Torch records.

Both old native predicates and the new integer IEEE oracle must pass. Only a
complete reference grants the finite comparison; --native-only is a separate
mathematical/physical check. No native program, compiler, or Torch runs here.
"""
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


r = module(HERE / "read_reference.py", "f64_complete_independent_reference")
q = r.q


def verify_native(execution, build_report):
    execution, build_report = Path(execution), Path(build_report)
    records_raw = q.read(execution / "cases.jsonl", 16 << 20)
    report_raw = q.read(execution / "report.json", 1 << 20)
    inputs = q.document(q.read(execution / "inputs.json", 1 << 20))
    for relative in inputs["sources"]:
        if relative.endswith(".py"):
            # Frozen replay dependencies still use SourceFileLoader internally.
            # Refuse a cached bytecode substitute before entering those readers.
            source = HERE.parents[1] / relative
            q.need(not Path(importlib.util.cache_from_source(str(source))).exists(),
                   (relative, "frozen replay requires source, not cached bytecode"))
    replay = module(HERE / "native_replay.py", "f64_original_complete_native_replay")
    original = replay.verify(execution.resolve(), build_report.resolve())
    q.need(original["status"] == "PASS_DIRECT_RANKN_F64_BINARY_ORDINARY_PURE_REPLAY"
           and original["cases"] == 512 and original["binary_calls"] == 1536,
           "all original physical replay gates, without selected-case substitution")
    q.need(records_raw.endswith(b"\n"), "complete native case stream")
    rows = [q.document(raw) for raw in records_raw.splitlines()]
    samples = r.samples()
    q.need(len(rows) == len(samples) == 512, "every native case in fixed order")
    words, hashes = 0, []
    for number, (row, sample) in enumerate(zip(rows, samples)):
        q.need(row["index"] == number and row["id"] == sample["id"] and row["input_sha256"] == q.digest(sample),
               "exact native input identity and ordering")
        q.need(row["status"] == "PASS" and row["operations"] == 3 and row["inputs_unchanged"] is True
               and row["outputs_survive_inputs"] is True and row["all_owners_reclaimed"] is True,
               "original lifecycle and immutability checks passed")
        q.need(set(row["outputs"]) == {"1", "2", "3"}, "all three native outputs")
        for action in (1, 2, 3):
            prediction = q.expected(sample, action, dtype="torch.float64", width=8)
            q.need(sample["expected"][str(action)] == prediction, "integer oracle equals frozen expectations")
            snapshot = row["outputs"][str(action)]
            words += q.validate_snapshot(snapshot, prediction)
            hashes.append(dict(id=sample["id"], action=action, snapshot_sha256=q.digest(snapshot)))
    q.need(q.read(execution / "cases.jsonl") == records_raw and q.read(execution / "report.json") == report_raw,
           "original native streams unchanged throughout complete replay")
    result = dict(status="PASS_DIRECT_RANKN_F64_BINARY_INDEPENDENT_NATIVE_READ",
                  cases=512, calls=1536, logical_words=words, integer_ieee_rounding=True,
                  all_original_native_predicates_preserved=True, original_replay=original,
                  actual_torch_comparison=False, snapshots_sha256=q.digest(hashes),
                  case_records_sha256=q.sha(records_raw), native_report_sha256=q.sha(report_raw),
                  native_executed=False, torch_executed=False, full_pytorch_rewrite_complete=False)
    return result, rows


def compare_snapshots(native, reference):
    q.need(set(native) == set(reference), "complete native/reference snapshot field sets")
    mismatches = [key for key in native if native[key] != reference[key] or type(native[key]) is not type(reference[key])]
    q.need(not mismatches, ("native/Torch snapshot mismatch", mismatches))


def verify(execution, build_report, reference=None, wheel=None):
    reference_result, reference_rows = None, None
    if reference is not None:
        q.need(wheel is not None, "complete original wheel required for actual reference comparison")
        reference_result, reference_rows = r.verify(reference, wheel)
    native_result, native_rows = verify_native(execution, build_report)
    matched = []
    if reference_rows is not None:
        q.need(len(native_rows) == len(reference_rows) == 512, "same full native/reference population")
        for native, actual in zip(native_rows, reference_rows):
            q.need(native["id"] == actual["input"]["id"] and native["input_sha256"] == actual["input_sha256"],
                   "comparison binds identical actual input bytes and geometry")
            for call in actual["calls"]:
                action = call["action"]
                try:
                    compare_snapshots(native["outputs"][str(action)], call["snapshot"])
                except ValueError as error:
                    raise ValueError((native["id"], action, str(error))) from error
                matched.append(dict(id=native["id"], action=action, snapshot_sha256=q.digest(call["snapshot"])))
        q.need(len(matched) == 1536 and q.digest(matched) == native_result["snapshots_sha256"],
               "complete identical native/reference output commitments")
    return dict(schema="heptatorch.rankn-f64-binary-independent-comparison.v1",
                status="PASS_DIRECT_RANKN_F64_BINARY_NATIVE_TORCH_COMPARISON" if matched
                       else "PASS_DIRECT_RANKN_F64_BINARY_INDEPENDENT_NATIVE_READ",
                cases=512, calls=1536, logical_words=native_result["logical_words"],
                actual_torch_comparison=bool(matched), independent_integer_oracle=True,
                complete_output_fields=["dtype", "shape", "strides", "offset", "numel", "width", "storage_bytes",
                                        "physical_hex", "logical_hex", "version", "is_view"],
                native=native_result, reference=reference_result,
                scope="CPU F64; frozen512 recipes; add/sub/mul; unit alpha; rank0..64; no AD",
                reference_input_immutability_scope="complete initial and per-call after snapshots and identities independently equal",
                native_executed=False, torch_executed=False, original35_qualified=False,
                full_pytorch_rewrite_complete=False,
                reader_sources={name: q.sha(q.read(HERE / name))
                                for name in ("compare_reference.py", "read_reference.py", "independent.py")})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("execution", "build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--reference", type=Path)
    parser.add_argument("--wheel", type=Path)
    parser.add_argument("--native-only", action="store_true")
    args = parser.parse_args()
    q.need(__debug__ and not args.output.exists(), "assertions enabled and fresh output")
    q.need((args.native_only and args.reference is None and args.wheel is None)
           or (not args.native_only and args.reference is not None and args.wheel is not None),
           "choose complete reference comparison or explicit native-only scope")
    result = verify(args.execution, args.build_report, args.reference, args.wheel)
    with args.output.open("x") as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps(result, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
