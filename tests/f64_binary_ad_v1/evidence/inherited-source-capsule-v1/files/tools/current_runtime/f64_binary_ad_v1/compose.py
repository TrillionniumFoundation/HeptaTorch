#!/usr/bin/env python3
"""Reproduce exact3147, then validate the whole two-leaf F64 AD successor."""
import argparse
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FORBIDDEN = (b'"function":"putw"', b'"function":"put4"', b'"function":"terror"',
             b'"function":"typed_store"', b'"function":"so_put"', b"buffer.store(",
             b"buffer.store_bytes(", b"buffer.try_new(", b"owner.drop(")

def module(path, name):
    spec = importlib.util.spec_from_file_location(name,path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[name] = result
    spec.loader.exec_module(result)
    return result

emit = module(HERE/"emit.py","f64binaryad_complete_emitter")

def compose(parent_path,parent3146_path,parent3143_path,parent3131_path,parent3125_path,
            chain_parent_path,saved_donor_path,seed_parent_path,base3112_path):
    emit.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
              "actual isolated complete source producer")
    lock_raw = (HERE/"inputs-lock.json").read_bytes()
    lock = json.loads(lock_raw)
    emit.need(lock["schema"] == "heptatorch.f64-binary-ad.whole-inputs.v1","complete input lock")
    before = {}
    for rel,expected in lock["files"].items():
        path = ROOT/rel
        raw = path.read_bytes()
        emit.need(emit.identity(raw) == expected,"complete fixed producer "+rel)
        before[str(path)] = emit.identity(raw)
    paths = [Path(p).resolve(strict=True) for p in (parent_path,parent3146_path,parent3143_path,
              parent3131_path,parent3125_path,chain_parent_path,saved_donor_path,seed_parent_path,base3112_path)]
    source_before = {str(p):emit.identity(p.read_bytes()) for p in paths}
    parent = paths[0].read_bytes()
    emit.need(emit.identity(parent) == emit.PARENT,"exact complete3147 parent")
    saved_path = list(sys.path)
    try:
        original = module(ROOT/"tools/current_runtime/current_f64_sgd_nan_v1/compose.py",
                          "f64binaryad_unchanged_complete3147_composer")
        reproduced,parent_admission = original.compose(*paths[1:])
    finally:
        sys.path[:] = saved_path
    emit.need(reproduced == parent,"entire3147 reproduced by unchanged complete original producer")
    candidate,kernels,emission = emit.generate(parent,ROOT)
    old = emit.functions(parent)
    common = module(ROOT/"tools/current_runtime/common2764_bool_bitwise_v1/compose.py",
                    "f64binaryad_original_common_structure")
    checker = module(ROOT/common.CHECKER,"f64binaryad_original_full_SSA")
    parser = module(ROOT/"tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py",
                    "f64binaryad_original_strict_parser")
    calls = module(ROOT/"tools/current_runtime/rankn_matmul_current3082_v1/basis-call-checker.py",
                   "f64binaryad_original_full_call_checker")

    def validate(raw):
        expected,_,_ = emit.generate(parent,ROOT)
        emit.need(raw == expected,"complete exact successor inverse")
        current = emit.functions(raw)
        structure = common.structural(parent,raw)
        for name,body in current.items():
            checker.check_function(name,body)
        parsed = parser.parse_source(raw)
        emit.need(parsed["definitions"] == current and not parsed["imports"] and not parsed["exports"],
                  "whole strict production parse")
        external = calls.check_calls({k:v.decode() for k,v in old.items()},
                                     {k:v.decode() for k,v in current.items()})
        roots = list(emit.WRAPPED)+emission["added_functions"]
        reachable,closure_external = common.closure(current,roots,checker.external(old))
        inherited = dict(parent_admission["complete_source_proof"]["inherited_readonly_closures"])
        inherited["f64sgd2971_value"] = parent_admission["complete_source_proof"]["SGD_value_readonly_closure"]
        readonly = {}
        for name,old_closure in inherited.items():
            prior,prior_ext = common.closure(old,[name],set())
            emit.need(not prior_ext and prior == old_closure,"complete original readonly closure "+name)
            new,new_ext = common.closure(current,[name],set())
            emit.need(not new_ext and all(not any(t in current[k] for t in FORBIDDEN) for k in new),
                      "complete successor readonly closure "+name)
            changed = sorted(k for k in set(prior)&set(new) if old[k] != current[k])
            emit.need(set(changed) <= {"f64ad_node_valid"},"only declared validator alters readonly closure")
            readonly[name] = {"original":prior,"current":new,"changed_whole_bodies":changed,
                              "added_names":sorted(set(new)-set(prior)),"removed_names":sorted(set(prior)-set(new))}
        selector,selector_ext = common.closure(current,[emit.PREFIX+"node_valid"],set())
        emit.need(not selector_ext and all(not any(t in current[k] for t in FORBIDDEN) for k in selector),
                  "complete new two-parent selector is readonly")
        return {"structure":structure,
          "strict_source_parser":{k:parsed[k] for k in ("functions","blocks","instructions")},
          "complete_internal_call_ABI_and_DAG":True,"exact_external_calls":external,
          "complete_dependency_closure":reachable,"complete_external_dependency_closure":closure_external,
          "inherited_readonly_closures":readonly,"new_selector_readonly_closure":selector}

    complete = validate(candidate)
    current = emit.functions(candidate)
    mutations = [
      ("missing-second-history-edge",candidate.replace(current[emit.PREFIX+"node_valid"],
         current[emit.PREFIX+"node_valid"].replace(b'{"value":80}',b'{"value":72}',1),1)),
      ("missing-second-Saved-check",candidate.replace(current[emit.PREFIX+"saved_check"],
         current[emit.PREFIX+"saved_check"].replace(b'{"value":288}',b'{"value":280}',1),1)),
      ("changed-old-SGD",candidate.replace(current["f64sgd2971_value"],
         current["f64sgd2971_value"].replace(b'"function":',b'"functionx":',1),1)),
      ("changed-old-Saved",candidate.replace(current["f64savedfix_accumulate_body"],
         current["f64savedfix_accumulate_body"].replace(b'"function":',b'"functionx":',1),1)),
      ("changed-old-command",candidate.replace(current["command"],
         current["command"].replace(b'"function":',b'"functionx":',1),1)),
    ]
    controls = []
    for name,bad in mutations:
        emit.need(bad != candidate,"real corrupt source "+name)
        try:
            validate(bad)
        except (ValueError,KeyError) as exc:
            controls.append({"name":name,"status":"PASS_EXPECTED_REJECTION","error":str(exc)})
        else:
            raise ValueError("corrupt source accepted "+name)
    emit.need((HERE/"inputs-lock.json").read_bytes() == lock_raw,"full input lock unchanged")
    emit.need(all(emit.identity(Path(p).read_bytes()) == v for p,v in before.items()),"all producer inputs unchanged")
    emit.need(all(emit.identity(Path(p).read_bytes()) == v for p,v in source_before.items()),"all nine source inputs unchanged")
    report = {"schema":"heptatorch.f64-binary-ad.source-admission.v1",
      "status":"PASS_COMPLETE_SOURCE_INVERSE","source":emit.identity(candidate),"functions":len(current),
      "full_original3147_admission":parent_admission,"emission":emission,"complete_source_proof":complete,
      "corruption_controls":controls,"inputs":before,
      "source_inputs":[{"path":p,**v} for p,v in source_before.items()],
      "all_complete_inputs_unchanged":True,"native_executed":False,"Torch_executed":False,"runtime_qualified":False}
    return candidate,kernels,report

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    fields = ("parent","parent3146","parent3143","parent3131","parent3125","chain-parent",
              "saved-donor","seed-parent","base3112","output")
    for name in fields:
        parser.add_argument("--"+name,type=Path,required=True)
    args = parser.parse_args()
    source,kernels,report = compose(*(getattr(args,n.replace("-","_")) for n in fields[:-1]))
    args.output.mkdir(parents=True,exist_ok=False)
    (args.output/"aggregate.hepta").write_bytes(source)
    (args.output/"kernels.hepta").write_bytes(kernels)
    (args.output/"emission.json").write_text(json.dumps(report["emission"],indent=2,sort_keys=True)+"\n")
    (args.output/"source-admission.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print(json.dumps({k:report[k] for k in ("status","source","functions","all_complete_inputs_unchanged")}),flush=True)

if __name__ == "__main__":
    main()
