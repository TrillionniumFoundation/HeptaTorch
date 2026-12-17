#!/usr/bin/env python3
"""Check all complete inverses and unchanged original Owner-model source, without native execution."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def load(name):
    spec = importlib.util.spec_from_file_location("f64_2712_check_" + name, HERE / (name + ".py"))
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source", type=Path, required=True)
    p.add_argument("--ancestor-source", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    if not (__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):
        p.error("use Python -I -S -B")
    a.output.mkdir(parents=True, exist_ok=False)
    binding = load("binding")
    paths = binding.source_paths()
    inputs = binding.Inputs()
    for path in paths:
        inputs.bind(path)
    admission = load("admission").derive()[1]
    runner = load("adapter").derive()[1]
    source = binding.model_source_contract(a.source, a.ancestor_source)
    inputs.recheck()
    result = dict(status="PASS_WHOLE_SOURCE_INVERSES_AND_UNCHANGED_ORIGINAL_F64_MODEL_ONLY",
        admission=admission, native_and_pure_runner=runner, model_source=source,
        producers={str(path.relative_to(binding.ROOT)):inputs.records[str(path.absolute())] for path in paths},
        producer_count=len(paths), complete_source_before_after_equal=True,
        native_executed=False, Torch_executed=False, numerical_qualification_granted=False)
    binding.save(a.output / "report.json", result)
    print(json.dumps(dict(status=result["status"], producers=len(paths))))


if __name__ == "__main__":
    main()
