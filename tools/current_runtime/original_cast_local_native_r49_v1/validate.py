#!/usr/bin/env python3
"""Check observer custody and strict comparison controls without numerical work."""
import argparse
import base64
import copy
import importlib.util
import json
import lzma
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("_original_cast_validate_records", HERE / "records.py")
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)


def refused(function):
    try:
        function()
    except ValueError:
        return True
    return False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--records-package", type=Path, required=True)
    parser.add_argument("--observer-package", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    R.require(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
              and not sys.flags.optimize, "run with python3 -I -S -B")
    plan, reference = R.load_population(args.records_package.absolute())
    observer, custody = R.load_observer(args.records_package.absolute())
    index = R.parse_json(R.read_regular(args.observer_package / "records/INDEX.json"))
    checks = {}
    for name, pin in R.OBSERVER_PINS.items():
        entry = index["members"][name]
        compressed = b"".join(base64.b64decode(R.read_regular(R.member(args.observer_package, p["name"])))
                              for p in entry["parts"])
        data = lzma.decompress(compressed)
        R.fixed_identity(data, pin, "independent observer archive " + name)
        checks["original_copy_byte_equal_" + name] = data == R.read_regular(HERE / "original" / name)
        checks["changed_original_refused_" + name] = refused(
            lambda data=data, pin=pin, name=name: R.fixed_identity(bytes([data[0] ^ 1]) + data[1:], pin, name))
    half = R.select_cases(plan, "half318")
    high = R.select_cases(plan, "highrank196")
    checks["complete_half318"] = len(half) == 318
    checks["complete_highrank196"] = len(high) == 196
    checks["half_populations_disjoint"] = not {c["id"] for c in half} & {c["id"] for c in high}
    checks["diagnostic_subset_retains_original_order"] = [c["id"] for c in R.select_cases(
        plan, "all3043", [594, 396])] == [396, 594]
    checks["duplicate_diagnostic_ids_refused"] = refused(lambda: R.select_cases(plan, "all3043", [396, 396]))
    checks["outside_population_refused"] = refused(lambda: R.select_cases(plan, "half318", [408]))
    checks["empty_diagnostic_subset_refused"] = refused(lambda: R.select_cases(plan, "all3043", []))
    checks["reference_self_comparison_exact"] = not observer["diff"](reference[0], copy.deepcopy(reference[0]))
    changed = copy.deepcopy(reference[0])
    value = changed["after"]["root_grad"]["value"]
    raw = value["raw_hex"]
    value["raw_hex"] = ("1" if raw[0] != "1" else "0") + raw[1:]
    ds = observer["diff"](reference[0], changed)
    checks["single_raw_bit_change_detected"] = len(ds) == 1 and ds[0]["path"] == "/after/root_grad/value/raw_hex"
    checks["no_float_tolerance"] = bool(observer["diff"]({"value": 1.0}, {"value": 1.0 + 2 ** -52}))
    checks["type_not_coerced"] = observer["diff"]({"value": 1}, {"value": 1.0})[0]["reason"] == "type"
    checks["missing_field_not_projected"] = observer["diff"]({"value": 1, "extra": 0}, {"value": 1})[0]["reason"] == "keys"
    checks["list_not_truncated"] = observer["diff"]([1, 2], [1])[0]["reason"] == "length"
    checks["warning_message_not_normalized"] = bool(observer["diff"](
        {"warnings": [{"type": "UserWarning", "message": "original"}]},
        {"warnings": [{"type": "UserWarning", "message": "modified"}]}))
    checks["duplicate_json_keys_refused"] = refused(lambda: R.parse_json(b'{"case_id":1,"case_id":2}'))
    checks["nonfinite_json_refused"] = refused(lambda: R.parse_json(b'{"value":NaN}'))
    checks["Torch_and_NumPy_not_imported"] = not any(
        n in ("torch", "numpy") or n.startswith(("torch.", "numpy.")) for n in sys.modules)
    R.require(all(checks.values()), "observer validation control failed")
    result = {"schema": "heptatorch.original-cast-local-validation.v1",
              "status": "PASS_ORIGINAL_CUSTODY_AND_STRICT_COMPARISON_CONTROLS", "checks": checks,
              "fixed_input_identities": R.PINS, "observer_identities": R.OBSERVER_PINS,
              "native_executed": False, "Torch_executed": False, "full_PyTorch_qualification": False}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    receipt = R.write_new(args.output, result)
    print(json.dumps({"status": result["status"], "checks": len(checks), "report": receipt}, sort_keys=True))


if __name__ == "__main__":
    main()
