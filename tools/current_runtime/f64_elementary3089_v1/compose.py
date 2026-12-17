#!/usr/bin/env python3
"""Run all original complete HIA checkers on direct-leaf F64 elementary AD over current3070."""
import argparse, hashlib, importlib.util, json, re, stat, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
PARENT = {"bytes": 10069571, "sha256": "f885d6362c2b5c04b160a857ce161b132f91d32d71b479e28daefeeb1dbd6007"}
GRAFT = {"bytes":11910,"sha256":"2404bad39f3f4bf5fc2639c38a5c71dc57d51f0ef4e948f8c3da51ab6ac9dd89","blob":"689941b005e075322f51bda8cf5d45ae1337b04b"}
SOURCE = {"bytes": 10131777, "sha256": "f097a9f46a8d76fbe769d9a6db09259f0805d3f8ba237a01fc40ac4298681832"}
COMMON = "tools/current_runtime/common2764_bool_bitwise_v1/compose.py"
PARSER = "tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py"
READONLY_ROOTS = (
    "halfclone2806_node_valid", "halfgraph2914_unary_structure", "halfgraph2914_saved_state",
    "halfscalar2975_constant_valid", "halfscalar2975_multiply_structure",
    "halfscalar2975_saved_state", "halfgradversion2990_has_computed_path",
    "halfmmad2962_leaf_valid", "halfmmad2962_save_valid", "halfmmad2962_shape_valid",
    "halfmmad2962_node_valid", "halfmmad2962_selected",
    "f64inplacead_constant_valid", "f64inplacead_node_valid",
    "f64inplacead_leaf_valid", "f64inplacead_contract_matches", "f64ad_node_valid")
def need(ok, message):
    if not ok: raise ValueError(message)
def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
def read(path):
    path = Path(path); a = path.lstat()
    need(stat.S_ISREG(a.st_mode) and not path.is_symlink() and a.st_nlink == 1,
         "ordinary single-link whole input")
    raw = path.read_bytes(); b = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == b.st_size and all(getattr(a, n) == getattr(b, n) for n in fields),
         "complete stable input through EOF")
    return raw
def module(path, name):
    before = read(path); spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    need(read(path) == before, "entire loaded module unchanged")
    return m
def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--parent", type=Path, required=True)
    p.add_argument("--donors", type=Path, required=True)
    p.add_argument("--checks", type=Path, required=True)
    p.add_argument("--graft", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "actual original isolated no-site no-bytecode source producer")
    inputs = {}
    def bind(path):
        path = Path(path).resolve(strict=True); raw = read(path)
        need(inputs.setdefault(str(path), pin(raw)) == pin(raw), "whole repeated input pin")
        return raw
    parent = bind(a.parent); need(pin(parent) == PARENT, "entire exact current3070 parent")
    graft_raw = bind(a.graft); need(pin(graft_raw) == {k:GRAFT[k] for k in ("bytes","sha256")},
                                   "whole frozen current graft source")
    bind(Path(__file__))
    lock = json.loads(bind(a.checks / "inputs-lock.json"))["files"]
    need(len(lock) == 7, "all seven original strict source-checker inputs")
    for path, expected in lock.items():
        need(pin(bind(a.checks / path)) == expected, "whole original checker input " + path)
    donor_manifest = json.loads(bind(a.donors / "materialization.json"))
    for name, expected in donor_manifest["files"].items():
        need(pin(bind(a.donors / name)) == {k:expected[k] for k in ("bytes","sha256")},
             "whole complete frozen donor source " + name)
    graft = module(a.graft, "whole_current_f64_elementary_graft")
    source, proof = graft.compose(parent, a.donors)
    need(pin(source) == SOURCE and proof["functions"] == 3089, "exact complete current3089 result")
    common = module(a.checks / COMMON, "whole_original_current_f64elementary_structure")
    need(common.ROOT == a.checks.resolve(), "original checker relative root without patches")
    structure = common.structural(parent, source)
    parser = module(a.checks / PARSER, "whole_original_current_f64elementary_strict_parser")
    old_parsed, new_parsed = parser.parse_source(parent), parser.parse_source(source)
    before, after = common.functions(parent), common.functions(source)
    need(old_parsed["definitions"] == before and new_parsed["definitions"] == after
         and not old_parsed["imports"] and not new_parsed["imports"]
         and not old_parsed["exports"] and not new_parsed["exports"],
         "complete original strict source envelopes and all definitions")
    checker = module(a.checks / common.CHECKER, "whole_original_current_f64elementary_external_checker")
    closure, external = common.closure(after, proof["changed_functions"] + proof["added_functions"],
                                       checker.external(before))
    readonly = {}
    forbidden = (b'"function":"putw"', b'"function":"terror"', b'"function":"typed_store"',
                 b'"function":"so_put"', b"buffer.store(", b"buffer.store_bytes(",
                 b"buffer.try_new(", b"owner.drop(")
    for root in READONLY_ROOTS:
        reachable, ex = common.closure(after, [root], set())
        need(not ex and all(not any(x in after[n] for x in forbidden) for n in reachable),
             "complete read-only admission closure " + root)
        readonly[root] = reachable
    need(all(pin(read(path)) == identity for path, identity in inputs.items()),
         "all complete original and new inputs unchanged")
    report = {"schema":"heptatorch.current3089-f64-elementary.source-admission.v1",
              "status":"PASS_CURRENT3089_COMPLETE_SOURCE_CHECKS_ONLY",
              "parent":PARENT,"source":SOURCE,"functions":3089,"complete_emission":proof,
              "structure":structure,
              "strict_source_parser":{k:new_parsed[k] for k in ("functions","blocks","instructions")},
              "complete_dependency_closure":closure,"complete_external_dependency_closure":external,
              "readonly_admission_closures":readonly,"inputs":inputs,"all_complete_inputs_unchanged":True,
              "complete_parent_inverse":True,"all_other3063_original_functions_unchanged":True,
              "all_original_half_matmul52_functions_unchanged":True,
              "native_executed":False,"Torch_executed":False,"runtime_qualified":False,
              "prior_numerical_qualification_transferred":False,"full_pytorch_rewrite_complete":False}
    a.output.mkdir(parents=True, exist_ok=False)
    (a.output / "aggregate.hepta").write_bytes(source)
    (a.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2)+"\n")
    (a.output / "complete-delta.hepta").write_bytes(b"".join(after[n] for n in proof["changed_functions"]+proof["added_functions"]))
    print(json.dumps({"status":report["status"],"source":SOURCE,"functions":3089,
                      "dependency_functions":len(closure),"readonly_roots":len(readonly),
                      "source_report":pin((a.output/"source-admission.json").read_bytes())}, sort_keys=True))
if __name__ == "__main__":
    main()
