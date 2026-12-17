#!/usr/bin/env python3
"""Extend opcode158 with Bool and Bool/I64 pairs; retain the entire I64 path."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = "0521a8013d721af4965831331d06ad29433d5fd67c9c75b06fadd6a827745503"
TARGET = "rankn_i64_bitwise_tensor"
ALIAS = "rankn_bool_bitwise_previous_tensor"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
LINKED = ("tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta",
          "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta",
          "tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py",
          "tools/current_runtime/linker_image16_v1/portable.py",
          "tools/current_runtime/rankn_logical_not_v2/build.py")


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "complete ordinary source")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and all(getattr(before, k) == getattr(after, k) for k in fields),
         "complete source unchanged during read")
    return raw


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    rows = {match[1].decode(): match[0] for match in matches}
    need(len(rows) == len(matches) == len(re.findall(rb"^fn ", raw, re.M)), "all unique native functions")
    return rows


def module(path, name):
    raw = read(path)
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    need(read(path) == raw, "imported complete producer unchanged")
    return value


def source_paths():
    return [HERE / name for name in ("compose.py", "derive.py", "build.py", "source-lock.json",
                                    "wrapper.hepta", "value.hepta")] + [ROOT / name for name in LINKED]


def generated(previous):
    added, proofs = module(HERE / "derive.py", "bool_bitwise_entire_body_derivation").specialize(previous)
    value = read(HERE / "value.hepta")
    value_entries = functions(value)
    need(list(value_entries) == ["rankn_bool_bitwise_value"] and next(iter(value_entries.values())) == value,
         "complete new Bool normalization and I64 bitwise scalar")
    added.update(value_entries)
    return added, proofs


def inverse(raw, expected_parent_sha256=BASE):
    current = functions(raw)
    wrapper = read(HERE / "wrapper.hepta")
    need(current.get(TARGET) == wrapper and ALIAS in current, "whole new dispatch and retained old I64 function")
    alias = current[ALIAS]
    original = alias.replace(("fn " + ALIAS + "(").encode(), ("fn " + TARGET + "(").encode(), 1)
    previous_functions = dict(current)
    previous_functions[TARGET] = original
    added, unused = generated(previous_functions)
    suffix = alias + b"".join(added[name] for name in sorted(added))
    need(raw.endswith(suffix), "complete exact added-function suffix")
    for name, body in added.items():
        need(current.get(name) == body, "entire added native function: " + name)
    parent = raw[:-len(suffix)].replace(wrapper, original, 1)
    need(sha(parent) == expected_parent_sha256, "entire explicitly bound parent restores byte for byte")
    return parent


def compose(parent_path, expected_parent_sha256=BASE):
    need(bool(re.fullmatch(r"[0-9a-f]{64}", expected_parent_sha256)), "explicit full parent SHA256")
    parent_path = Path(parent_path).resolve(strict=True)
    sources = [parent_path, *source_paths()]
    before = {str(p): dict(bytes=len(raw), sha256=sha(raw)) for p in sources for raw in [read(p)]}
    parent = read(parent_path)
    need(sha(parent) == expected_parent_sha256, "exact complete requested parent")
    previous = functions(parent)
    lock = json.loads(read(HERE / "source-lock.json"))
    need(lock["schema"] == "heptatorch.rankn-bool-bitwise.source-lock.v1" and lock["base_source_sha256"] == BASE,
         "explicit fixed original algorithm domain")
    need(not any(name.startswith("rankn_bool_bitwise_") for name in previous), "vacant private namespace")
    for name, pin in lock["dependencies"].items():
        need(name in previous and sha(previous[name]) == pin, "entire frozen native dependency: " + name)
    for name, pin in lock["native_files"].items():
        need(sha(read(HERE / name)) == pin, "whole native producer: " + name)
    need(set(lock["linked_source_inputs"]) == set(LINKED), "complete fixed original linked-source input census")
    for name, pin in lock["linked_source_inputs"].items():
        whole = read(ROOT / name)
        need(dict(bytes=len(whole), sha256=sha(whole)) == pin, "whole original linker/source producer: " + name)
    wrapper = read(HERE / "wrapper.hepta")
    need(functions(wrapper) == {TARGET: wrapper}, "one complete original-entry replacement")
    added, proofs = generated(previous)
    original = previous[TARGET]
    alias = original.replace(("fn " + TARGET + "(").encode(), ("fn " + ALIAS + "(").encode(), 1)
    need(set(added).isdisjoint(previous) and ALIAS not in previous, "no name collision")
    suffix = alias + b"".join(added[name] for name in sorted(added))
    raw = parent.replace(original, wrapper, 1) + suffix
    current = functions(raw)
    need(set(current) == set(previous) | set(added) | {ALIAS}, "complete native function census")
    need([name for name in previous if previous[name] != current[name]] == [TARGET], "every other old body unchanged")
    need(inverse(raw, expected_parent_sha256) == parent, "complete source inverse")
    for name in [TARGET, ALIAS, *added]:
        body = current[name]
        parameters = [item.split(b":", 1)[0] for group in re.findall(rb"^block [A-Za-z0-9_]+\(([^\n]*)\)$", body, re.M)
                      for item in group.split(b",") if item]
        assigned = re.findall(rb"^  ([A-Za-z0-9_]+):[A-Za-z0-9_]+ =", body, re.M)
        need(len(parameters + assigned) == len(set(parameters + assigned)), "whole SSA names: " + name)
        for target in re.findall(rb'\{"function":"([A-Za-z0-9_]+)"\}', body):
            need(target.decode() in current, "all native callees exist")
    need(before == {str(p): dict(bytes=len(raw), sha256=sha(raw)) for p in sources for raw in [read(p)]},
         "all complete production inputs unchanged")
    report = dict(schema="heptatorch.rankn-bool-bitwise.source-admission.v1", status="PASS_COMPLETE_SOURCE_INVERSE",
        parent_source_sha256=expected_parent_sha256, parent_functions=len(previous), source_sha256=sha(raw),
        source_bytes=len(raw), functions=len(current), added_functions=[ALIAS, *sorted(added)],
        changed_parent_functions=[TARGET], complete_parent_inverse=True, complete_old_I64_body_alias=True,
        specializations=proofs, opcode=158, actions={"1": "bitwise_and", "2": "bitwise_or", "3": "bitwise_xor"},
        dtypes=[1, 2], dtype_pairs=4, maximum_rank=64, cpu_only=True, noAD_only=True,
        prior_I64_I64_body_preserved=True, original_other_dtype_refusals_preserved=True,
        native_executed=False, runtime_qualified=False, previous_qualification_transferred=False,
        full_pytorch_rewrite_complete=False, inputs=before)
    return raw, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--expected-parent-sha256", default=BASE)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source, report = compose(args.parent, args.expected_parent_sha256)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: report[k] for k in ("status", "functions", "source_sha256", "complete_parent_inverse")}))


if __name__ == "__main__":
    main()
