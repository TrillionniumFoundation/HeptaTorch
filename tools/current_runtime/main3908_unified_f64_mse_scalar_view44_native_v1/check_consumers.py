#!/usr/bin/env python3
"""Bind and compile the own4005 consumer chain; never start a native process."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import traceback
import types
HERE = Path(__file__).resolve().parent
_common = (HERE/"common.py").read_bytes()
if hashlib.sha256(_common).hexdigest() != "3f5c43d2c271a51059d29fd159d96da68ab0730be966a6c5efd3e0b68b560605":
    raise ValueError("complete own4005 common source")
C = types.ModuleType("mse_consumer_common")
C.__file__ = str(HERE/"common.py")
exec(compile(_common,C.__file__,"exec",dont_inherit=True,optimize=0),C.__dict__)

def signature(tree, name, wanted):
    matches = [n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name == name]
    C.need(len(matches) == 1,"one actual function: " + name)
    args = matches[0].args
    C.need([a.arg for a in args.args] == wanted and not args.posonlyargs
           and not args.kwonlyargs and args.vararg is None and args.kwarg is None,
           "complete actual producer API: " + name)

def run(expected,output):
    inputs = C.Inputs()
    spec = C.contract(expected,inputs)
    report = dict(schema="heptatorch.mse4005.scalar-view44-consumer-source.v1",status="FAIL_SOURCE",
        actual_CPython_SOURCE=True,actual_compiler=False,actual_native=False,actual_Torch=False,
        qualification_granted=False,complete_inputs=inputs.rows,complete_checks=[])
    def check(ok,label):
        C.need(ok,label); report["complete_checks"].append(label)
    try:
        check(spec["native_execution_enabled"] is False and spec["actual_source_qualification"] is None
              and spec["actual_native_image"] is None and spec["native_qualification"] is None,
              "immutable disabled native template")
        texts,trees = {},{}
        def parse(raw,name):
            tree = ast.parse(raw,filename=name)
            compile(tree,name,"exec",dont_inherit=True,optimize=0)
            return tree
        for name,pin in spec["local_inputs"].items():
            raw = inputs.bind(C.relative(HERE,name),pin); texts[name] = raw
            if name.endswith(".py"):
                trees[name] = parse(raw,str(HERE/name))
        bind = lambda pin:inputs.bind(C.relative(C.ROOT,pin["path"]),pin)
        source = C.decode(bind(spec["source_contract"]))
        checker_raw = bind(spec["source_checker"])
        checker = inputs.module(C.relative(C.ROOT,spec["source_checker"]["path"]),
            spec["source_checker"],"mse_current_source_interfaces")
        checker.validate_contract(source)
        check(checker.SOURCE == spec["candidate_source"]
              and checker.CONTRACT == {k:spec["source_contract"][k] for k in ("bytes","sha256")},
              "exact checker/contract/source binding")
        check(source["packing_strategy"] == spec["packing_strategy"]
              and source["complete_counts"] == dict(core_functions=4005,native_definitions=4033,
                  global_exports=4016,all_calls=45256,external_calls=31701,objects=64,
                  changed_units=13,whole_unchanged_units=51)
              and source["qualification_only_counts"] == dict(core_functions=4005,
                  native_definitions=4034,global_exports=4017,all_calls=45264,
                  external_calls=31708,objects=64),"exact separate main/probe populations")
        check(spec["strict_external_call_limit"] == source["limits"]["strict_external_calls"] == 32768
              and spec["packing_limits"] == dict(functions=256,blocks=2560,instructions=8192)
              and spec["original_source_object_stack_limits"]["blocks_per_function"] == 256
              and spec["original_source_object_stack_limits"]["stack_path_bytes"] == 8384512
              and spec["original_source_object_stack_limits"]["stack_bytes"] == 8388608,
              "all original compiler/call/stack hard bounds")
        check(spec["regression_population"] == dict(state_copy_cases=50,successful_shared_cases=36,
              native_protocol_refusals=14,AD_lifetime_cases=5,native_cases_per_cold_image=55,
              cold_images=2,pinned_reference_cases=41,complete_cross_execution_comparisons=82,
              owned_entry_processes=17,owned_entry_seed_sessions=2,application_sessions=110,
              independent_outer_supervised_phases=5,cold_build_processes=130,
              additional_joint_preparation_processes=2),"original actual regression populations")
        cases = C.decode(texts["cases.json"])
        check(len(cases["state_copy_cases"]) == 50 and len(cases["AD_lifetime_cases"]) == 5
              and cases["actual_native"] is False,"all original numerical/lifetime source cases")
        L,old,parent = checker.report_dependencies(source,bind)
        check(L.PARENT_CHECKER == source["immediate_parent_checker"]
              and L.PARENT_CONTRACT == source["immediate_parent_contract"]
              and L.COMPONENT == source["canonical_component"]
              and L.CANDIDATE == source["complete_candidate_functions"],
              "complete original parent and authored component bindings")
        check(spec["view44_component"] == source["authored_component"]
              and spec["view44_parent_source_contract"] == source["immediate_parent_contract"]
              and source["complete_inverse_layers"]["current_to4005_scalar"] == dict(
                  replacements=14,additions=0,exact_edits=29,unchanged_body_moves=7)
              and spec["scalar_broadcast_component"] == parent["authored_component"],
              "actual scalar-view44 component and complete repaired parent are separately bound")
        parsed = {"checker":parse(checker_raw,"checker"),
            "lineage":parse(bind(source["lineage"]),"lineage"),
            "controls":parse(bind(source["lineage_controls"]),"controls"),
            "parent":parse(bind(source["immediate_parent_checker"]),"parent")}
        interfaces = {
            "checker":{
                "validate_complete_source_report":["value","C","bind"],
                "compare_complete_source_reports":["left","right","C","bind"],
                "reconstruct_current_aggregate":["C","plan","builder","bind"],
                "read_saved_parts":["manifest","expected","count","logical_path","bind"],
                "run":["output"]},
            "lineage":{
                "load_parent":["binding","bind","source_module"],
                "complete_inverse":["binding","parent_context","component_raw","candidate_raw",
                    "current_raw","current_plan_raw","current_units"],
                "execute_parent":["binding","parent_context","inverse","output","bind","relative","attempt"],
                "validate_current_source_report":["value","binding","original","parent","bind"],
                "compare_complete_source_reports":["left","right","binding","original","parent","bind"]},
            "controls":{"run":["L","builder","component_raw","candidate_raw","parent_source_raw"]},
            "parent":{"run":["output"]}}
        for scope,rows in interfaces.items():
            for name,args in rows.items():
                signature(parsed[scope],name,args)
                check(True,"actual Python interface " + scope + ":" + name)
        for filename,name,args in (
            ("prepare.py","prepare",["spec","output","inputs"]),
            ("build.py","source_admission",["spec","source","inputs"]),
            ("build.py","inspect_build",["B","inspector","elf","spec","source","directory","inputs"])):
            signature(trees[filename],name,args); check(True,"consumer interface " + name)
        required = {
            "prepare.py":{"run":1,"validate_complete_source_report":1,
                "read_saved_parts":1,"reconstruct_current_aggregate":1},
            "build.py":{"validate_complete_source_report":1,"compare_complete_source_reports":1}}
        for filename,wanted in required.items():
            got = {}
            for node in ast.walk(trees[filename]):
                if isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute):
                    name = node.func.attr; got[name] = got.get(name,0)+1
            for name,count in wanted.items():
                check(got.get(name) == count,"actual consumer call " + filename + ":" + name)
        check(all(b'def main(' in texts[name] for name in ("prepare.py","build.py","run.py",
              "owned_entry.py","native_gate.py","state_copy_reference.py","state_copy_join.py")),
              "all future actual command entries retained")
        check(all(b'PASS_UNIFIED4005_TWO_COLD_AND_OWNED_ENTRY_PREPARATION' in texts[name]
                  for name in ("build.py","run.py","owned_entry.py","native_gate.py"))
              and b'PASS_UNIFIED4005_LOWLEVEL_NATIVE_GATE_ONLY' in texts["native_gate.py"],
              "whole producer/consumer image statuses")
        check(all(b'"complete_parent4005_scalar_source"' in texts[name] for name in ("prepare.py","build.py"))
              and b'"whole_parent4005_scalar_SOURCE_reports_compared"' in texts["build.py"]
              and b'"whole_parent3997_loan_SOURCE_reports_compared"' in texts["build.py"]
              and b'"whole_parent3997_SOURCE_reports_compared"' in texts["build.py"]
              and b'"whole_parent3991_SOURCE_reports_compared"' in texts["build.py"]
              and b'"complete_parent3963_source"' not in texts["build.py"],
              "new parent3997 wrapper; unchanged3991 and deeper reports retain their old checkers")
        report.update(source=spec["candidate_source"],native_contract=C.identity(C.encode(spec)),
            complete_local_sources={n:C.identity(r) for n,r in texts.items()},
            complete_inputs_after=inputs.recheck(),status="PASS_FINITE_CONSUMER_SOURCE_ONLY")
    except BaseException:
        report["status"] = "FAIL_SOURCE"
        report["complete_failure"] = traceback.format_exc()
        raise
    finally:
        C.write(output/"consumer-source-report.json",report)
    return report

def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--contract-sha256",required=True)
    p.add_argument("--output",type=Path,required=True)
    a = p.parse_args()
    output = a.output.absolute()
    C.need(output.resolve() == output and not output.exists(),"fresh SOURCE consumer output")
    output.mkdir(parents=True)
    result = run(a.contract_sha256,output)
    print(json.dumps(dict(status=result["status"],checks=len(result["complete_checks"]),
                         actual_native=False),sort_keys=True))

if __name__ == "__main__":
    main()
