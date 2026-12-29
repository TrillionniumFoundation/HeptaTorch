#!/usr/bin/env python3
"""Apply one exact whole Module method to a new source110 tree; no native rebuild or fallback."""
import argparse
import ast
import hashlib
import json
from pathlib import Path, PurePosixPath

HERE = Path(__file__).resolve().parent


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def need(value, message):
    if not value:
        raise ValueError(message)


def write(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--parent-index", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    spec = json.loads((HERE / "PYTHON_PATCH_SPEC.json").read_bytes())
    parent_index_raw = args.parent_index.read_bytes()
    need(pin(parent_index_raw) == spec["parent_index"], "exact original 6ca source index")
    parent_index = json.loads(parent_index_raw)
    files = parent_index["files"]
    need(len(files) == 110 and len(parent_index["limits"]) == 14 and parent_index["unit_count"] == 64,
         "complete original source110 and original fourteen limits")
    before = (HERE / "functions/Module.zero_grad.before.py").read_bytes()
    after = (HERE / "functions/Module.zero_grad.after.py").read_bytes()
    need(pin(before) == spec["before"] and pin(after) == spec["after"], "exact whole method bodies")
    need(not args.output.exists(), "fresh separate source-only output")
    all_before = {}
    actual_names = set()
    for path in args.parent.rglob("*"):
        need(not path.is_symlink(), "no source symlinks")
        if path.is_file():
            actual_names.add(path.relative_to(args.parent).as_posix())
    need(actual_names == set(files), "exact original complete source file set")
    for name, identity in files.items():
        relative = PurePosixPath(name)
        need(not relative.is_absolute() and ".." not in relative.parts, "safe source paths")
        raw = (args.parent / name).read_bytes()
        need(pin(raw) == identity, "parent file changed: " + name)
        all_before[name] = raw
    need(set(spec["files"]) <= set(files), "all three patched copies present")
    result = dict(all_before)
    for name, identities in spec["files"].items():
        raw = all_before[name]
        need(pin(raw) == identities["before"] and raw.count(before) == 1, "whole preimage: " + name)
        patched = raw.replace(before, after)
        need(pin(patched) == identities["after"] and patched.count(after) == 1, "whole postimage: " + name)
        ast.parse(patched, filename=name)
        result[name] = patched
    restored = {name: raw.replace(after, before) if name in spec["files"] else raw
                for name, raw in result.items()}
    need(restored == all_before, "complete inverse recovers all original 110 files")
    destination = args.output / "candidate"
    for name, raw in result.items():
        target = destination / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
        need(target.read_bytes() == raw, "complete output readback: " + name)
    index = dict(schema="heptatorch.integrated-compat.source110.r53.v1",
                 status="PASS_INTEGRATED_SOURCE_ONLY", actual_source=True,
                 unit_count=64, limits=parent_index["limits"],
                 files={name: pin(raw) for name, raw in sorted(result.items())},
                 parent_index=spec["parent_index"], extension="integrated_module_gradient_r54_v1:client-control",
                 native_implementation_unchanged=True, native_build_reused=spec["parent_native_sha256"],
                 new_cold_build_performed=False, actual_native=None,
                 full_module_contract_qualified=False, full_pytorch_rewrite_complete=False)
    write(args.output / "SOURCE_INDEX.json", index)
    stable = all((args.parent / name).read_bytes() == raw for name, raw in all_before.items())
    need(stable, "all parent files unchanged after materialization")
    report = dict(schema="heptatorch.module-gradient.client-source.r54.v1", status="PASS_SOURCE_ONLY",
                  changed_files=spec["files"], exact_whole_method=True, complete_inverse_source110=True,
                  parent_unchanged=True, output110_readback=True, unit_count=64, limits=parent_index["limits"],
                  source_index=pin((args.output / "SOURCE_INDEX.json").read_bytes()),
                  actual_cold_build=False, actual_native_tests=False,
                  unchanged_parameter_methods=True, no_python_numerical_fallback=True,
                  unresolved_native_zero_grad_cases_retained=True)
    write(args.output / "REPORT.json", report)
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
