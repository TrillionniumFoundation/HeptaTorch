#!/usr/bin/env python3
"""Join the complete logical-not mutation implementation to typed training2914.

The original four native composers supply every added HIA body. Only the public
command wrapper changes in the typed-training parent. All old entry routes,
readonly closures, ABI checks and complete parent bytes are checked.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import types

HERE = Path(__file__).resolve().parent
PARENT = {"bytes": 9503602, "sha256": "78fcc927f4f2cd40cf4244fc085511f8648797c6a3386a8459b68bb47b46539e"}
PARENT_FUNCTIONS = 2914
EXPECTED_FUNCTIONS = 2925
COMMON = "tools/current_runtime/common2764_bool_bitwise_v1/compose.py"
INPLACE = "tools/current_runtime/rankn_inplace_not_v1/compose.py"
FLOAT = "tools/current_runtime/rankn_inplace_logical_float_v1/compose.py"
GRAD = "tools/current_runtime/rankn_inplace_logical_float_grad_v1/compose.py"
LOOKUP = "tools/current_runtime/rankn_inplace_logical_float_lookup_v3/compose.py"
PARSER = "tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py"
FUNCTION = re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n", re.M)
OWN = ("compose.py", "inputs-lock.json", "build.py", "freeze.py")


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    p = Path(path)
    a = p.lstat()
    need(stat.S_ISREG(a.st_mode) and not p.is_symlink(), "complete ordinary input " + str(p))
    raw = p.read_bytes()
    b = p.lstat()
    need(len(raw) == a.st_size and all(getattr(a, k) == getattr(b, k)
        for k in ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns")),
        "stable complete input " + str(p))
    return raw


def functions(raw):
    rows = list(FUNCTION.finditer(raw))
    result = {m[1].decode(): m[0] for m in rows}
    need(len(rows) == len(result) == len(re.findall(rb"^fn ", raw, re.M)), "complete unique functions")
    return result


def module(path, name):
    raw = read(path)
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    need(read(path) == raw, "whole original imported producer unchanged")
    return result


def lookup_module(root):
    path = root / LOOKUP
    original = read(path)
    before = 'original["functions"] == 2788 and candidate["functions"] == 2789'
    after = 'original["functions"] == 2924 and candidate["functions"] == 2925'
    a, b = before.encode(), after.encode()
    need(original.count(a) == 1 and b not in original, "one explicit combined source census")
    effective = original.replace(a, b, 1)
    need(effective.count(b) == 1 and effective.replace(b, a, 1) == original,
         "every original lookup composer byte restored")
    value = types.ModuleType("typed_training_complete_original_lookup_composer")
    value.__file__ = str(path)
    exec(compile(effective, str(path) + ":typed-training-census", "exec",
                 dont_inherit=True, optimize=0), value.__dict__)
    return value, dict(original=identity(original), effective=identity(effective),
        edits=[dict(before=before, after=after, occurrences=1)],
        complete_original_inverse=True,
        original_strict_parser_and_entire_lookup_inverse_unchanged=True)


def generate(parent, repository):
    root = Path(repository).resolve(strict=True)
    need(identity(parent) == PARENT, "whole exact independently reconstructed typed-training2914 parent")
    before = functions(parent)
    need(len(before) == PARENT_FUNCTIONS and b"rankn_inplace_not_" not in parent,
         "complete parent census and vacant mutation namespace")
    lock_path = HERE / "inputs-lock.json"
    original_lock = read(lock_path)
    pins = json.loads(original_lock)
    need(pins["schema"] == "heptatorch.typed-training-inplace.original-inputs.v1",
         "exact original producer lock schema")
    inputs = {}
    for relative, pin in pins["files"].items():
        need(identity(read(root / relative)) == pin, "whole original producer " + relative)
        inputs[relative] = pin
    own = {name: identity(read(HERE / name)) for name in OWN}
    inplace = module(root / INPLACE, "typed_training_original_inplace")
    floating = module(root / FLOAT, "typed_training_original_float")
    gradient = module(root / GRAD, "typed_training_original_grad")
    lookup, lookup_derivation = lookup_module(root)
    common = module(root / COMMON, "typed_training_original_structure")
    need(b'{"value":60028}' not in parent, "vacant public opcode60028 in full source")

    first = inplace.assemble(parent)
    second, extra, float_derivation = floating.assemble(first)
    third, gradient_derivation = gradient.assemble(second)
    source, lookup_proof = lookup.assemble(third)
    after = functions(source)
    need([len(functions(x)) for x in (first, second, third, source)] == [2920, 2924, 2924, 2925],
         "all four complete original native composer populations")
    added = sorted(set(after) - set(before))
    need(len(added) == 11 and set(before).issubset(after), "exact eleven added complete native functions")
    need([n for n in before if before[n] != after[n]] == ["command"],
         "all2913 original non-entry bodies unchanged")
    alias = inplace.ALIAS
    original_command = after[alias].replace(("fn " + alias + "(").encode(), b"fn command(", 1)
    need(original_command == before["command"], "entire previous typed-training command retained")
    inverse = source
    for name in added:
        need(inverse.count(after[name]) == 1, "one exact added native body")
        inverse = inverse.replace(after[name], b"", 1)
    need(inverse.count(after["command"]) == 1, "one new whole public command")
    inverse = inverse.replace(after["command"], original_command, 1)
    need(inverse == parent, "every complete typed-training parent byte restored")

    # Execute the original complete block, call, cycle, readonly and full-u64
    # singleton extension predicates on the actual combined source.
    structure = inplace.structural(parent, source, common)
    original_parser = module(root / PARSER, "typed_training_original_strict_parser")
    parsed_parent = original_parser.parse_source(parent)
    parsed_source = original_parser.parse_source(source)
    need(parsed_parent["definitions"] == before and parsed_source["definitions"] == after,
         "strict production parser consumes both complete sources")
    need(not parsed_parent["imports"] and not parsed_source["imports"] and
         not parsed_parent["exports"] and not parsed_source["exports"],
         "complete original aggregate source envelope")
    checker = module(root / common.CHECKER, "typed_training_original_external_declarations")
    closure, external = common.closure(after, added, checker.external(before))
    need(all(identity(read(root / p)) == pin for p, pin in inputs.items()) and
         all(identity(read(HERE / p)) == pin for p, pin in own.items()) and
         read(lock_path) == original_lock, "all complete original and new producers unchanged")
    return source, dict(schema="heptatorch.typed-training-inplace.source-admission.v1",
        status="PASS_COMPLETE_TYPED_TRAINING_AND_INPLACE_SOURCE_JOIN",
        parent=PARENT, source=identity(source), functions=len(after),
        original_files=inputs, own_files=own,
        changed_functions=["command"], added_functions=added,
        original_nonentry_functions_unchanged=2913, complete_parent_inverse=True,
        entire_original_entry_retained=True, complete_original_float_derivation=float_derivation,
        complete_original_gradient_derivation=gradient_derivation,
        complete_original_lookup_derivation=lookup_proof,
        whole_original_lookup_composer_inverse=lookup_derivation,
        structure=structure, complete_dependency_closure=closure,
        complete_external_dependency_closure=external,
        strict_source_parser={key: parsed_source[key] for key in ("functions", "blocks", "instructions")},
        strict_parent_parser={key: parsed_parent[key] for key in ("functions", "blocks", "instructions")},
        all_complete_inputs_unchanged=True, opcode=60028,
        original_version_overlap_address_preflight_and_commit_preserved=True,
        native_executed=False, runtime_qualified=False, full_pytorch_rewrite_complete=False)


def expected_lock(report):
    keys = ("parent", "source", "functions", "original_files", "own_files", "changed_functions",
            "added_functions", "complete_dependency_closure", "complete_external_dependency_closure")
    return dict(schema="heptatorch.typed-training-inplace.complete-source-lock.v1",
                **{k: report[k] for k in keys})


def compose(parent_path, expected_parent_sha256=PARENT["sha256"], repository=None):
    need(__debug__ and expected_parent_sha256 == PARENT["sha256"], "exact parent and assertions enabled")
    root = HERE.parents[2] if repository is None else Path(repository)
    parent = read(parent_path)
    source, report = generate(parent, root)
    lock_path = HERE / "source-lock.json"
    lock = read(lock_path)
    need(json.loads(lock) == expected_lock(report), "all complete frozen source and dependency identities")
    need(read(parent_path) == parent and read(lock_path) == lock, "whole parent and source lock unchanged")
    report["source_lock"] = identity(lock)
    return source, report


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("--parent", type=Path, required=True)
    p.add_argument("--repository", type=Path, default=HERE.parents[2])
    p.add_argument("--expected-parent-sha256", default=PARENT["sha256"])
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    source, report = compose(args.parent, args.expected_parent_sha256, args.repository)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: report[k] for k in ("status", "source", "functions")}, sort_keys=True))


if __name__ == "__main__":
    main()
