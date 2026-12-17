#!/usr/bin/env python3
"""Admit complete ordinary F64 elementary AD chains to the existing no-grad fill operation."""
import argparse
import hashlib
import importlib.util
import json
import re
import stat
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = dict(bytes=10222049, sha256="0071b4a2f82aca7735f88b1041a00b7d338b3de5f7d53bacf601e46ff12d1ffa")
PREFIX = "f64elementaryfill3132_previous_"
WRAPPED = ("u1524_rankn_fill_admit",)
FUNCTION = re.compile(rb"^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n", re.M | re.S)


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "ordinary entire input")
    raw = path.read_bytes()
    after = path.lstat()
    need(len(raw) == before.st_size and all(getattr(before, key) == getattr(after, key)
         for key in ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")),
         "whole input stayed unchanged")
    return raw


def functions(raw):
    rows = list(FUNCTION.finditer(raw))
    result = {row[1].decode(): row[0] for row in rows}
    need(len(result) == len(rows) == len(re.findall(rb"^fn ", raw, re.M)), "all unique complete functions")
    need(FUNCTION.sub(b"", raw) in (b"", b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"),
         "all bytes covered by exact source envelopes")
    return result


def module(path, name):
    original = read(path)
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    need(read(path) == original, "whole imported checker unchanged")
    return result


def compose(parent_path):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated complete source gate")
    parent = read(parent_path)
    need(pin(parent) == PARENT, "whole exact elementary-matmul3131 predecessor")
    before = functions(parent)
    need(len(before) == 3131, "all3131 predecessor functions")
    lock_raw = read(HERE / "inputs-lock.json")
    lock = json.loads(lock_raw)
    inputs = {str(HERE / "inputs-lock.json"): pin(lock_raw), str(parent_path): PARENT}
    for relative, expected in lock["files"].items():
        need(not Path(relative).is_absolute() and ".." not in Path(relative).parts, "contained locked input")
        path = ROOT / relative
        need(pin(read(path)) == expected, "whole locked source " + relative)
        inputs[str(path)] = expected
    replaced = functions(read(HERE / "kernels.hepta"))
    need(set(replaced) == set(WRAPPED) and not any(name.startswith(PREFIX) for name in before),
         "exact one replacement and fresh private namespace")
    added = {}
    inverses = {}
    for name in WRAPPED:
        alias = PREFIX + name
        declaration = ("fn " + name + "(").encode()
        renamed = ("fn " + alias + "(").encode()
        need(before[name].count(declaration) == 1 and renamed not in before[name], "one original declaration")
        added[alias] = before[name].replace(declaration, renamed, 1)
        need(added[alias].replace(renamed, declaration, 1) == before[name], "entire original alias inverse")
        inverses[name] = dict(original=pin(before[name]), alias=alias, alias_pin=pin(added[alias]),
                              replacement=pin(replaced[name]), complete_original_inverse=True)
    source = parent
    for name in WRAPPED:
        need(source.count(before[name]) == 1, "one complete original body")
        source = source.replace(before[name], replaced[name], 1)
    suffix = b"".join(added[name] for name in sorted(added))
    source += suffix
    restored = source[:-len(suffix)]
    for name in reversed(WRAPPED):
        need(restored.count(replaced[name]) == 1, "one complete inverse body")
        restored = restored.replace(replaced[name], before[name], 1)
    need(restored == parent, "entire3131 predecessor inverse")
    after = functions(source)
    need(len(after) == 3132 and set(after) == set(before) | set(added), "complete3132 census")
    need(all(after[name] == raw for name, raw in before.items() if name not in replaced),
         "all3130 other complete predecessor functions unchanged")
    structure_module = module(ROOT / "tools/current_runtime/common2764_bool_bitwise_v1/compose.py", "elementaryfill3132_structure")
    structure = structure_module.structural(parent, source)
    checker = module(ROOT / structure_module.CHECKER, "elementaryfill3132_ssa")
    for name, body in after.items():
        checker.check_function(name, body)
    parser = module(ROOT / "tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py", "elementaryfill3132_envelopes")
    parsed = parser.parse_source(source)
    need(parsed["definitions"] == after and not parsed["imports"] and not parsed["exports"],
         "strict whole production envelopes")
    calls = module(ROOT / "tools/current_runtime/rankn_matmul_current3082_v1/basis-call-checker.py", "elementaryfill3132_calls")
    external = calls.check_calls({name: raw.decode() for name, raw in before.items()},
                                {name: raw.decode() for name, raw in after.items()})
    closure, closure_external = structure_module.closure(after, sorted(set(WRAPPED) | set(added)), checker.external(before))
    readonly, readonly_external = structure_module.closure(after, ["f64mixed3118_chain_valid"], set())
    forbidden = (b'"function":"putw"', b'"function":"terror"', b'"function":"typed_store"',
                 b'"function":"so_put"', b"buffer.store(", b"buffer.store_bytes(", b"buffer.try_new(", b"owner.drop(")
    need(not readonly_external and all(not any(token in after[name] for token in forbidden) for name in readonly),
         "complete new F64 fill admission probe closure remains readonly")
    for name in ("f64ad_step", "f64ad_seed", "f64ad_accumulate", "f64mmad2806_previous_f64ad_backward",
                 "f64mmad2806_input_backward", "f64inplacead_step", "f64inplacead_saved_check", "f64ad_chain_check",
                 "sgd", "matmul", "command", "release_backward_saved", "u1524_rankn_fill_tensor",
                 "u1524_rankn_fill_command", "u1524_rankn_fill_lookup", "u1524_rankn_fill_address",
                 "f64mmad2806_leaf_base", "f64mmunary2845_input_check", "trainingf64_input_layout_step"):
        need(after[name] == before[name], "unchanged complete existing core " + name)
    need(all(pin(read(path)) == expected for path, expected in inputs.items()), "all entire source inputs unchanged")
    report = dict(schema="heptatorch.f64-elementary-fill3132.complete-source.v1", status="PASS_COMPLETE_SOURCE_INVERSE",
                  parent=PARENT, source=pin(source), functions=3132, changed_functions=list(WRAPPED),
                  added_functions=sorted(added), unchanged_parent_functions=3130, complete_parent_inverse=True,
                  whole_function_inverses=inverses, all3132_function_SSA_checked=True, structure=structure,
                  strict_source_parser={key: parsed[key] for key in ("functions", "blocks", "instructions")},
                  exact_external_calls=external, complete_dependency_closure=closure,
                  complete_external_dependency_closure=closure_external, readonly_admission_closure=readonly,
                  inputs=inputs, all_complete_inputs_unchanged=True,
                  existing_fill_address_store_no_grad_Version_and_rollback_unchanged=True,
                  generic_linear_backward_seed_step_and_SGD_unchanged=True,
                  native_executed=False, Torch_executed=False, previous_qualification_transferred=False,
                  full_pytorch_rewrite_complete=False)
    return source, report


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source, report = compose(args.parent)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "source", "functions", "changed_functions", "added_functions")}), flush=True)


if __name__ == "__main__":
    main()
