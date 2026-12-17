#!/usr/bin/env python3
"""The complete old full-gate resource wrapper, specialized only for48case fields."""
from pathlib import Path
import sys
import types
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import binding
import derive
ORIGINAL = "tests/f64_inplace_ad_saved_v1/gate_stage.py"


def effective():
    lock = __import__("json").loads(binding.read(_COMPLETE_ORIGINAL_GATE_DIRECTORY / "source-lock.json"))
    raw = binding.read(binding.ROOT / ORIGINAL, lock["original_sources"][ORIGINAL]["sha256"])
    changes = [
        ('"heptatorch.f64-saved-full-native-resource.v1"', '"heptatorch.typed2990.original48-full-resource.v1"', 1),
        ('"heptatorch.f64-saved-full-gate-attempt.v1"', '"heptatorch.typed2990.original48-full-gate-attempt.v1"', 1),
        ('"PASS_105_NATIVE_F64_SAVED_CASES"', '"PASS_ALL48_NATIVE_AD_CASES"', 1),
        ('report["cases"]==report["sessions"]==105', 'report["cases"]==report["sessions"]==48', 1),
        ('report["actual_backward_calls"]==321', 'report["actual_backward_calls"]==384', 1),
        ('report["genuine_Saved_errors"]==24', 'report["genuine_Saved_errors"]==96', 1),
        ('"all105 complete actual numeric or pure sessions"', '"all48 complete actual numeric or pure sessions"', 1),
        ('"FAIL_COMPLETE_F64_SAVED_GATE_RETAINED"', '"FAIL_COMPLETE_AD48_GATE_RETAINED"', 1),
    ]
    return derive.apply(raw, changes, "whole original full-population resource profile and process")


def main():
    text, proof = effective()
    module = types.ModuleType("ad48_original_full_resource")
    module.__file__ = str(Path(__file__))
    exec(compile(text, str(Path(__file__)), "exec"), module.__dict__)
    return module.main()


if __name__ == "__main__":
    main()
