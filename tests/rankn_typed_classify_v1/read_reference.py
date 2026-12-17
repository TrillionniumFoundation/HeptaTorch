#!/usr/bin/env python3
"""Read the complete actual 731-by-three capture without executing Torch."""
import argparse
from collections import Counter
import hashlib
import importlib.util
import json
from pathlib import Path
import time

HERE = Path(__file__).resolve().parent


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("fresh pure-reader report path required")
    started = time.monotonic()
    run = module(HERE / "run.py", "typed_classify_complete_original_reference_reader")
    samples, observations, original = run.read_reference(args.reference.absolute())
    install = module(HERE / "installation_readback.py", "typed_classify_immutable_inventory_reader")
    physical = install.read(args.reference, original)
    dtype_cases = Counter(str(sample["tensors"][0]["dtype"]) for sample in samples)
    operation_calls = Counter(result["operation"] for row in observations.values() for result in row["results"])
    producer = {str(path): dict(bytes=path.stat().st_size,
                               sha256=hashlib.sha256(path.read_bytes()).hexdigest())
                for path in sorted(HERE.glob("*.py"))}
    report = dict(status="PASS_COMPLETE_TYPED_CLASSIFICATION_REFERENCE_READBACK",
                  cases=len(samples), calls=sum(row["calls"] for row in observations.values()),
                  success_calls=original["success_calls"], error_calls=original["error_calls"],
                  cases_sha256=original["cases_sha256"], observations_sha256=original["observations_sha256"],
                  complete_original_reader_inverse=run.DERIVATION,
                  all_cases_in_original_fixed_order=True, full_gzip_EOF=True,
                  complete_original_graph_and_snapshot_predicates=True,
                  original_input_cases_by_dtype=dict(sorted(dtype_cases.items())),
                  actual_operation_counts=dict(sorted(operation_calls.items())),
                  complete_immutable_installation=physical, producer=producer,
                  Torch_executed=False, native_executed=False, native_qualified=False,
                  elapsed_seconds=time.monotonic()-started)
    if (report["cases"] != 731 or report["calls"] != 2193
            or report["success_calls"] != 2193 or report["error_calls"]):
        raise ValueError("entire actual classification population")
    if report["actual_operation_counts"] != {"isfinite": 731, "isinf": 731, "isnan": 731}:
        raise ValueError("each literal unary operation covers the entire fixed population")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "cases", "calls", "success_calls", "error_calls", "native_executed")}, sort_keys=True))


if __name__ == "__main__":
    main()
