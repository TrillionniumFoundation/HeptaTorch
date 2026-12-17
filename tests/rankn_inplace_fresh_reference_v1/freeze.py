"""Freeze new actual H reference inputs, then execute every unchanged physical predicate."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("fresh_inplace_freeze_reference", HERE / "reference.py")
reference = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reference)
s, c = reference.s, reference.c


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    c.need(sys.flags.isolated and sys.flags.dont_write_bytecode and __debug__,
           "ordinary isolated full reference freezer; no Torch or native execution")
    config = c.read(args.config)
    required = {"base_reference", "base_control", "float_reference", "float_control",
        "source_root", "source_preflight", "installation_proof", "physical_readback",
        "coordinator_report", "oracle_lock"}
    c.need(set(config) == required and all(isinstance(value, str) and Path(value).is_absolute()
           for value in config.values()), "all actual absolute paths stated explicitly")
    args.output = args.output.absolute()
    args.output.mkdir(parents=True, exist_ok=False)
    try:
        fixed = reference.fixed_reports(config)
        source_proof = s.complete_fresh_sources(config)
        inventories = {name: reference.full_inventory(config[name]) for name in
                       ("base_reference", "base_control", "float_reference", "float_control")}
        current_sources = set(s.source_paths()) | {args.config.absolute(), Path(__file__).resolve()}
        current_sources.update(Path(path) for path in source_proof["all_actual_source_inputs"])
        current_sources.update(Path(row["path"]) for row in fixed.values())
        current_sources.update((Path(config["source_preflight"]), Path(config["source_root"]) / "derivation.json"))
        inputs = {str(path.absolute()): c.identity(path) for path in sorted(current_sources)}
        base = dict(schema="heptatorch.inplace-not.fixed-actual-reference.v1",
            producer_sha256="1f47c0bcb5ca71db1a33e71e4d0d82ed2b39fd2a28bb687bda87b9eb3a3f66fd",
            recorded_reference_root=config["base_reference"], recorded_control_root=config["base_control"],
            reference={name: {key: row[key] for key in ("bytes", "sha256")}
                       for name, row in inventories["base_reference"].items()},
            control={name: {key: row[key] for key in ("bytes", "sha256")}
                     for name, row in inventories["base_control"].items()},
            complete_original_modes={group: {name: row["mode"] for name, row in inventories[key].items()}
                for group, key in (("reference", "base_reference"), ("control", "base_control"))},
            current_lock_producers=inputs,
            installation_proof=dict(path=config["installation_proof"], **c.identity(config["installation_proof"])))
        base_path = args.output / "base-lock.json"
        c.save(base_path, base)
        value = dict(schema="heptatorch.inplace-fresh-reference.fixed-execution.v1",
            config=config, complete_reference_and_control_inventories=inventories,
            complete_fixed_actual_H_reports=fixed, source_inputs=inputs,
            base_lock=dict(file=base_path.name, **c.identity(base_path)),
            original_reference_reader_unchanged=True,
            original_float_reader_requires_complete_source_inverse=True,
            previous_blocked_attempts_reclassified=False,
            physical_admission_not_assumed_from_lock_creation=True)
        lock_path = args.output / "reference-lock.json"
        c.save(lock_path, value)
        configured = types.SimpleNamespace(reference=Path(config["base_reference"]),
            reference_control=Path(config["base_control"]), float_reference=Path(config["float_reference"]),
            reference_lock=lock_path)
        reference.configure(configured)
        rows, proof = reference.read(configured.reference, configured.reference_control, lock_path)
        c.need(len(rows) == 784 and proof["physical_reference_admission"] == "PASS",
               "entire fresh base and float physical readers actually completed")
        c.save(args.output / "complete-reference-readback.json", proof)
        c.need({path: c.identity(path) for path in inputs} == inputs, "all freezer and actual original sources unchanged")
        result = dict(status="PASS_COMPLETE_FRESH_H_REFERENCE_LOCK_AND_ORIGINAL_READERS",
            selected_rows=len(rows), original_base_recipes=289, original_base_rows=578,
            original_base_actual_calls=1156, entire_float_recipes=226, entire_float_rows=238,
            entire_float_actual_calls=476, selected_noad_float_rows=206,
            complete_readback=dict(path=str(args.output / "complete-reference-readback.json"),
                                  **c.identity(args.output / "complete-reference-readback.json")),
            frozen_lock=dict(path=str(lock_path), **c.identity(lock_path)),
            source_inputs=inputs, all_original_inputs_unchanged=True,
            Torch_calls_executed_here=0, native_calls_executed_here=0,
            numerical_native_qualification=False, prior_blocked_capture_qualification_changed=False)
        c.save(args.output / "report.json", result)
        print(json.dumps({key: result[key] for key in ("status", "selected_rows", "frozen_lock")}, sort_keys=True))
    except BaseException:
        c.save(args.output / "failure.json", dict(status="FAIL_FRESH_REFERENCE_ADMISSION_RETAINED",
            traceback=traceback.format_exc(), numerical_native_qualification=False))
        raise


if __name__ == "__main__":
    main()
