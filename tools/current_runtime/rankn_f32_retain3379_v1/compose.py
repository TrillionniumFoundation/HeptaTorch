#!/usr/bin/env python3
"""Compose F32 chain and retained gradients on complete fixed current3379."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
PARENT = {"bytes":11077742,"sha256":"c9214eef78282883663fe8b186f5ca98e7905f7ce94ab52ae62365729e40ef2f"}
CANDIDATE = {"bytes":11114946,"sha256":"f4539917249bb2449ceeda894c4b279ffd68af88a96025bac85f30e4a72022d0"}
PACKAGE_FILES = frozenset(("emit.py", "compose.py", "helpers.hepta", "replacements.hepta",
                          "derivation.json", "fixed-type-kernels.json", "README.md", "basis-build.py",
                          "basis-source-checker.py", "basis-call-checker.py",
                          "basis-ssa-slot-checker.py", "manifest.json"))
LIMITS = {"source_bytes": 1048576, "object_bytes": 1048576, "functions": 256,
          "blocks": 2560, "blocks_per_function": 256, "instructions": 8192,
          "parameters": 16, "results": 3, "objects": 64, "link_bytes": 8388608,
          "stack_path_bytes": 8384512, "stack_bytes": 8388608, "stack_reserve_bytes": 4096}
SSA_SLOT_LIMIT = 2047
KERNEL_NAMES = tuple(["add64","addf","dtype_width","mul64","mulf","multiply_high","object_address","pack64","packf","ranknmmad3128_muladd","ranknmmad3128_multiply","scalar_add_preserving_bits","shrjam","so_data_base","so_uget","typed_load","typed_store"])


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(),
         "complete ordinary source input")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and all(getattr(before, name) == getattr(after, name)
         for name in fields), "source remained stable during whole read")
    return raw


def unique_object(pairs):
    result = {}
    for name, value in pairs:
        need(name not in result, "duplicate JSON key: " + name)
        result[name] = value
    return result


def document(raw):
    return json.loads(raw, object_pairs_hook=unique_object,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError("nonfinite JSON: " + value)))


def module(name, raw):
    value = types.ModuleType("f32_retain3379_" + name.replace(".", "_").replace("-", "_"))
    value.__file__ = str(HERE / name)
    exec(compile(raw, value.__file__, "exec"), value.__dict__)
    return value


def package():
    manifest_raw = read(HERE / "manifest.json")
    manifest = document(manifest_raw)
    need(set(manifest) == {"schema", "component", "parent", "candidate", "function_counts", "changed",
                          "added", "source_origin", "limits", "ssa_slot_limit", "files", "qualification"},
         "exact manifest fields")
    need(manifest["schema"] == "heptatorch.rankn-f32-retain3379.manifest.v1"
         and manifest["component"] == "rankn_f32_retain3379_v1"
         and manifest["parent"] == PARENT and manifest["candidate"] == CANDIDATE,
         "fixed complete source identities")
    need(manifest["function_counts"] == {"parent": 3379, "candidate": 3390, "unchanged_parent": 3358}
         and manifest["limits"] == LIMITS and manifest["ssa_slot_limit"] == SSA_SLOT_LIMIT,
         "original function counts and compiler budgets")
    need(set(path.name for path in HERE.iterdir()) == PACKAGE_FILES
         and set(manifest["files"]) == PACKAGE_FILES - {"manifest.json"},
         "exact complete package inventory")
    files = {}
    for name, expected in manifest["files"].items():
        raw = read(HERE / name)
        need(pin(raw) == expected, "whole component source pin: " + name)
        if name.endswith(".py"):
            ast.parse(raw, filename=str(HERE / name))
        files[name] = raw
    return manifest_raw, manifest, files


def compose(parent_path):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use isolated Python -I -S -B")
    manifest_raw, manifest, files = package()
    E, P, S, C, L = (module(name, files[name]) for name in
                     ("emit.py", "basis-build.py", "basis-source-checker.py",
                      "basis-call-checker.py", "basis-ssa-slot-checker.py"))
    need(E.PARENT == PARENT and E.CANDIDATE == CANDIDATE
         and P.LIMITS == LIMITS and L.LIMIT == SSA_SLOT_LIMIT,
         "fixed emitter, original parser and compiler budgets")
    need(manifest["changed"] == list(E.REPLACED) and manifest["added"] == list(E.ADDED),
         "complete manifest function lists")
    parent = read(parent_path)
    need(pin(parent) == PARENT, "complete fixed current3379 source required")
    recipes = document(files["derivation.json"])
    source, proof, old_parse, current_parse = E.emit(
        parent, recipes, files["helpers.hepta"], files["replacements.hepta"], P)
    old, current = old_parse["definitions"], current_parse["definitions"]
    kernels = document(files["fixed-type-kernels.json"])
    need(tuple(kernels) == KERNEL_NAMES and len(kernels) == 17, "all seventeen original typed kernels")
    for name, row in kernels.items():
        need(set(row) == {"body", "identity"} and type(row["body"]) is str, "exact complete kernel record")
        body = row["body"].encode("ascii")
        need(pin(body) == row["identity"] and old[name] == body and current[name] == body,
             "entire current dtype kernel unchanged: " + name)
    need(all(current_parse["signatures"][name] == old_parse["signatures"][name] for name in old),
         "all original parameter, result and effect signatures unchanged")
    slots = {}
    for name, body in current.items():
        S.check_function(name, body)
        slots[name] = L.highest_slot(body)
        need(slots[name] <= SSA_SLOT_LIMIT, "original SSA slot budget: " + name)
    external = C.check_calls({name: body.decode("ascii") for name, body in old.items()},
                             {name: body.decode("ascii") for name, body in current.items()})
    need(read(parent_path) == parent and read(HERE / "manifest.json") == manifest_raw,
         "entire parent and manifest unchanged")
    need(set(path.name for path in HERE.iterdir()) == PACKAGE_FILES, "final package inventory")
    for name, raw in files.items():
        need(read(HERE / name) == raw, "complete component input unchanged: " + name)
    report = dict(schema="heptatorch.rankn-f32-retain3379.source-admission.v1",
                  status="PASS_COMPLETE_SOURCE_ONLY", **proof,
                  manifest=pin(manifest_raw), complete_inputs={name: pin(raw) for name, raw in files.items()},
                  all_original_signatures_unchanged=True,
                  all17_complete_current_dtype_kernels_unchanged=True,
                  all_function_original_block_structure_checked=True,
                  all_function_highest_ssa_slot_checked=True,
                  maximum_highest_ssa_slot=max(slots.values()), ssa_slot_limit=SSA_SLOT_LIMIT,
                  changed_and_added_highest_ssa_slot={name: slots[name] for name in (*E.REPLACED, *E.ADDED)},
                  whole_internal_call_arity_and_DAG_checked=True,
                  unchanged_external_call_contract=external,
                  original_native_budgets=LIMITS, native_partition_checked=False,
                  all_complete_inputs_unchanged=True, parent_current3379=True, candidate_current3390=True,
                  future_research_profile_accepted=False, default_runtime_changed=False,
                  numerical_results_inherited=False, native_executed=False, Torch_executed=False,
                  full_pytorch_rewrite_complete=False, production="HOLD")
    return source, report


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source, report = compose(args.parent)
    args.output.mkdir(parents=True, exist_ok=False)
    source_path, report_path = args.output / "aggregate.hepta", args.output / "source-admission.json"
    source_path.write_bytes(source)
    report_path.write_text(json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n")
    need(read(source_path) == source, "entire emitted source readback")
    print(json.dumps({key: report[key] for key in ("status", "source", "functions", "changed", "added")}),
          flush=True)


if __name__ == "__main__":
    main()
