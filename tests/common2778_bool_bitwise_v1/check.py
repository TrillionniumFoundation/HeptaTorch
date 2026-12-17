#!/usr/bin/env python3
"""Check complete465 source adapters and physical capture roots without running tensors."""
import argparse
import ast
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import binding as b
import derive


def span(raw, name):
    node = next(n for n in ast.parse(raw).body if isinstance(n, ast.FunctionDef) and n.name == name)
    return b"".join(raw.splitlines(keepends=True)[node.lineno-1:node.end_lineno])


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in b.FIELDS:
        parser.add_argument("--" + name.replace("_", "-"), type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    b.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "whole original assertions under Python-I-S-B")
    out = args.output.resolve(); out.mkdir(parents=True, exist_ok=False)
    result = dict(schema="heptatorch.common2778.original465.source-check.v1", status="FAIL",
                  native_executed=False, Torch_executed=False, full_cold_admission_executed=False)
    try:
        configured = b.configure(args)
        paths = b.capture_paths(b.original_local_names())
        before = {name: dict(path=str(path), **b.identity(path)) for name, path in paths.items()}
        native, native_proof = derive.coordinator()
        pure, pure_proof = derive.pure()
        original_coordinator = b.load(b.OLD / "coordinator.py", "common2778_original465_source_checker")
        old_native, old_native_proof = original_coordinator.derive()
        old_pure = b.read(b.OLD / "replay.py")
        b.need(span(native, "read_reference") == span(old_native, "read_reference"),
               "whole original reference reader is byte-identical")
        for name in ("inventory", "resource_source"):
            b.need(span(pure, name) == span(old_pure, name),
                   "whole original physical inventory and OOM replay function: " + name)
        gate = derive.load_native()
        original_derivation = b.load(b.OLD / "derive.py", "common2778_original465_body_derivations")
        complete_original_proofs = {}
        for name in ("native", "reference", "collect_reference", "controls"):
            body, proof = original_derivation.derive(name)
            (out / ("original-" + name + ".py")).write_bytes(body)
            complete_original_proofs[name] = proof
        samples = gate.cases.cases()
        fixed = json.loads(b.read(b.OLD / "inputs-lock.json"))
        b.need(len(samples) == len({row["id"] for row in samples}) == fixed["cases"] == 465
               and sum(len(row["actions"]) for row in samples) == fixed["calls"] == 1395
               and gate.cases.digest(samples) == fixed["cases_sha256"]
               and fixed["success_calls"] == 1347 and fixed["error_calls"] == 48,
               "entire immutable ordered original465 population without observed expected values")
        b.need(gate.binder.SOURCE_SHA256 == b.SOURCE_SHA256,
               "actual native route uses the new complete admission")
        pure_module = b.load(HERE / "replay.py", "common2778_original465_complete_pure_source_check")
        unused, resource_proof = pure_module.resource_source(original_derivation)
        b.need(resource_proof["complete_native_controls_inverse"] is True,
               "every original allocation/status/recovery predicate remains in the pure reader")
        b.need(b.validate_capture({name: str(path) for name, path in paths.items()}) == paths,
               "exact complete actual-root capture roundtrip")
        after = {name: dict(path=str(path), **b.identity(path)) for name, path in paths.items()}
        b.need(before == after, "every original and candidate physical producer unchanged")
        (out / "complete-native.py").write_bytes(native)
        (out / "complete-pure.py").write_bytes(pure)
        result.update(status="PASS_COMPLETE_ORIGINAL465_SOURCE_INVERSES_AND_PHYSICAL_CAPTURE",
            source_sha256=b.SOURCE_SHA256, original_source_sha256=b.ORIGINAL_SOURCE_SHA256,
            original_parent_source_sha256=b.ORIGINAL_PARENT_SHA256, actual_execution_lock=b.execution(),
            original_cases=465, original_reference_calls=1395, expected_errors=48,
            complete_native_adapter=native_proof, complete_pure_adapter=pure_proof,
            complete_original_coordinator=old_native_proof,
            complete_original_producer_inverses=complete_original_proofs,
            complete_original_resource_replay=resource_proof,
            physical_source_files=before, physical_source_count=len(before),
            actual_source_roots=[str(b.ROOT), str(configured.baseline_root)],
            all_physical_sources_unchanged=True, original2704_numerical_qualification_transferred=False,
            original_2699_2678_2671_admission_is_mandatory_during_execution=True,
            complete_eight_cold_admission_is_mandatory_during_execution=True)
    except BaseException as error:
        result["error"] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
        raise
    finally:
        (out / "report.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
        print(json.dumps({k: result.get(k) for k in ("status", "original_cases", "original_reference_calls", "error")}),
              flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
