"""Run the original whole-source checks on all 3485 complete functions.

The complete factory source and its four original checkers are fixed inputs.
Only original_static_gates is called; no compiler or tensor code is executed.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat

HERE = Path(__file__).resolve().parent
PINNED = {
    "basis-factory-source.py": {"bytes": 15231, "sha256": "ac4447db267f64cb21a5469fc259089477e075413b696941d96a34bd35c04956"},
    "basis-source-checker.py": {"bytes": 9493, "sha256": "9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"},
    "basis-dense-parser.py": {"bytes": 18770, "sha256": "46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71"},
    "basis-call-checker.py": {"bytes": 12760, "sha256": "2467cc360b9178e007b9929939b05657cc16ac5bb6a3c15efa0c56d9c812aa51"},
    "basis-ssa-slot-checker.py": {"bytes": 3762, "sha256": "512b3ae595821ba00ad3229407495352390ae18e96e29189baa057a95fdedae7"},
}


def need(value, message):
    if not value:
        raise ValueError("3485 original source gates: " + message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "regular complete input")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    need(all(getattr(before, n) == getattr(after, n) for n in fields) and len(raw) == before.st_size,
         "stable whole input")
    return raw


def source_paths():
    return [Path(__file__).resolve(), *[HERE/n for n in PINNED]]


def original():
    for name, expected in PINNED.items():
        need(pin(read(HERE/name)) == expected, "entire fixed original source: " + name)
    path = HERE/"basis-factory-source.py"
    spec = importlib.util.spec_from_file_location("_unchanged_3485_original_static_factory", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    need(module.BASIS == {n: p for n, p in PINNED.items() if n != path.name},
         "the unchanged factory identifies all four original checkers")
    return module


def prove(parent, candidate):
    need(type(parent) is bytes and type(candidate) is bytes, "complete source bytes")
    before = {str(p): read(p) for p in source_paths()}
    factory = original()
    need(len(factory.functions(parent)) == 3485, "all 3485 parent functions")
    report = factory.original_static_gates(parent, candidate)
    need(report["functions"] == 3485 and report["all_function_SSA_checked"]
         and report["original_call_arity_and_DAG"]
         and report["original_highest_SSA_limit"] == 2047
         and report["maximum_highest_SSA_slot"] <= 2047
         and report["native_block_parameter_limit"] == 16,
         "all original complete source gates and limits remain active")
    need(all(read(Path(p)) == raw for p, raw in before.items()), "all complete original checkers unchanged")
    return dict(report, whole_parent=pin(parent),
        whole_original_source_producers={p: pin(raw) for p, raw in before.items()},
        original_factory_function_executed_unchanged="original_static_gates",
        native_compilation_executed=False, numerical_qualification_transferred=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    parent, candidate = read(args.parent), read(args.candidate)
    report = prove(parent, candidate)
    need(read(args.parent) == parent and read(args.candidate) == candidate, "both whole source inputs unchanged")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        json.dump(report, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({k: report[k] for k in ("status", "functions", "whole_source",
        "maximum_highest_SSA_slot", "original_highest_SSA_limit", "native_or_Torch_executed")}, sort_keys=True))


if __name__ == "__main__":
    main()
