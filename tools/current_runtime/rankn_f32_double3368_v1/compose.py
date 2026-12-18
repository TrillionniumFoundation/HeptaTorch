#!/usr/bin/env python3
"""Apply the frozen F32 double-matmul predicates to one complete fixed current3368."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import sys

HERE = Path(__file__).resolve().parent
PARENT = dict(bytes=11037028, sha256="5652f9c16954f41c17ab67f0b2a9aad674cdfcb8208a502ba92c596c87a7169c")
FUNCTIONS = 3368

def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(),
         "whole ordinary input")
    raw = path.read_bytes()
    after = path.lstat()
    need(len(raw) == before.st_size and all(getattr(before, k) == getattr(after, k)
         for k in ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")),
         "complete stable input")
    return raw

def module(name):
    path = HERE / name
    raw = read(path)
    spec = importlib.util.spec_from_file_location("f32_double_" + name.replace(".", "_"), path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    need(read(path) == raw, "complete checker did not change")
    return value

def replace(raw, before, after):
    need(raw.count(before) == 1 and after not in raw, "unique whole function replacement")
    at = raw.index(before)
    value = raw.replace(before, after, 1)
    need(value.count(after) == 1 and value.replace(after, before, 1) == raw,
         "whole source global inverse")
    need(value[:at] + before + value[at + len(after):] == raw, "whole source coordinate inverse")
    return value, at

def compose(parent_path):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use isolated Python -I -S -B")
    index_raw = read(HERE / "source-index.json")
    index = json.loads(index_raw)
    need(set(p.name for p in HERE.iterdir()) == set(index["files"]) | {"source-index.json"},
         "complete component package census")
    for name, expected in index["files"].items():
        raw = read(HERE / name)
        need(pin(raw) == expected, "whole component source " + name)
        if name.endswith(".py"):
            ast.parse(raw)
    E, P, S, C, L = (module(n) for n in (
        "emit.py", "basis-build.py", "basis-source-checker.py",
        "basis-call-checker.py", "basis-ssa-slot-checker.py"))
    parent = read(parent_path)
    need(pin(parent) == PARENT, "complete fixed current3368 parent")
    old_parse = P.parse_source(parent)
    old = old_parse["definitions"]
    need(len(old) == FUNCTIONS and not old_parse["imports"] and not old_parse["exports"],
         "strict complete parent functions")
    originals_raw = read(HERE / "original-functions.json")
    originals = json.loads(originals_raw)
    need(set(originals) == set(E.NAMES), "all three complete original predicates")
    need(all(old[n].decode() == originals[n] for n in E.NAMES), "current whole bodies match originals")
    changed, ledgers = E.derive(old)
    need(b"".join(changed[n] for n in E.NAMES) == read(HERE / "component-delta.hepta"),
         "every emitted delta byte")
    need(ledgers == json.loads(read(HERE / "function-inverse.json")), "every function derivation field")
    source, edits = parent, []
    for name in E.NAMES:
        before = source
        source, at = replace(source, old[name], changed[name])
        edits.append(dict(name=name, position=at, before=pin(before), after=pin(source),
                          original_function=pin(old[name]), replacement_function=pin(changed[name])))
    current_parse = P.parse_source(source)
    current = current_parse["definitions"]
    need(list(current) == list(old) and len(current) == FUNCTIONS,
         "entire function census and order unchanged")
    need({n for n in old if current[n] != old[n]} == set(E.NAMES),
         "only three complete original predicates changed")
    need(all(current[n] == body for n, body in old.items() if n not in E.NAMES),
         "all remaining 3365 current bodies unchanged")
    inverse_global = source
    for name in reversed(E.NAMES):
        inverse_global, _ = replace(inverse_global, changed[name], old[name])
    need(inverse_global == parent, "complete current3368 parent byte inverse")
    inverse_coordinates = source
    for edit in reversed(edits):
        name, at = edit["name"], edit["position"]
        need(inverse_coordinates[at:at + len(changed[name])] == changed[name],
             "complete reverse coordinate body")
        inverse_coordinates = inverse_coordinates[:at] + old[name] + inverse_coordinates[at + len(changed[name]):]
        need(pin(inverse_coordinates) == edit["before"], "entire reverse coordinate stage")
    need(inverse_coordinates == parent, "independent complete coordinate inverse")
    slots = {}
    for name, body in current.items():
        S.check_function(name, body)
        slots[name] = L.highest_slot(body)
        need(slots[name] <= L.LIMIT == 2047, "original SSA slot bound: " + name)
    external = C.check_calls({n: b.decode() for n, b in old.items()},
                             {n: b.decode() for n, b in current.items()})
    calllines = lambda b: re.findall(rb'call\([^\n]*?\) \{"function":"[^"]+"\}', b)
    need(all(calllines(old[n]) == calllines(current[n]) for n in current),
         "all entire current direct-call sequences unchanged")
    type_closure = json.loads(read(HERE / "fixed-type-kernels.json"))
    need(all(old[n].decode() == row["body"] and pin(old[n]) == row["identity"]
             for n, row in type_closure.items()), "all complete fixed dtype kernel bodies match current")
    need(read(parent_path) == parent and read(HERE / "source-index.json") == index_raw,
         "complete parent and source index unchanged")
    for name, expected in index["files"].items():
        need(pin(read(HERE / name)) == expected, "complete final component source " + name)
    report = dict(schema="heptatorch.rankn-f32-double.current3368.source.v1",
                  status="PASS_COMPLETE_SOURCE_ONLY", parent=PARENT, source=pin(source),
                  functions=FUNCTIONS, changed=list(E.NAMES), added=[],
                  all3365_other_function_bodies_unchanged=True, all_calls_unchanged=True,
                  whole_global_inverse=True, whole_coordinate_inverse=True,
                  function_ledgers=ledgers, whole_source_edits=edits,
                  maximum_highest_ssa_slot=max(slots.values()), changed_highest_ssa_slot={n: slots[n] for n in E.NAMES},
                  all_function_SSA_and_original_limits_checked=True,
                  complete_internal_call_ABI_and_DAG_checked=True, external_calls=external,
                  exact_type_kernel_closure=list(type_closure),
                  source_index=pin(index_raw), all_complete_inputs_unchanged=True,
                  native_executed=False, Torch_executed=False, numerical_qualification_transferred=False,
                  nonleaf_retain_grad_implemented=False, general_partial58_expanded=False,
                  full_pytorch_rewrite_complete=False, production="HOLD")
    return source, report

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source, report = compose(args.parent)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(json.dumps({k: report[k] for k in ("status", "source", "functions", "changed")}), flush=True)

if __name__ == "__main__":
    main()
