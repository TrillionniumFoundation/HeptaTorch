#!/usr/bin/env python3
"""Compile and inspect the exact own3963 consumers without starting native tools."""
import argparse
import ast
import copy
import hashlib
from pathlib import Path
import traceback
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
NATIVE = ROOT / "tools/current_runtime/main3908_unified_f64_cumsum_native_v1"
COMMON = {"bytes":5156,"sha256":"9184fa09a739373c8ab06fa8ca6b6896914a6c3a47fe0942aaf6672e2db8db7b"}
NATIVE_CONTRACT = {"bytes":19477,"sha256":"ce93843e8be5ed1672a499be47493162648efa2b51c1e6f98240d71c455f19a8"}
SOURCE_CONTRACT = {"bytes":80462,"sha256":"39ffaf1d03785f8d323964b63b7367257a0724739d223c7eb45a9e6d91e56406"}
SOURCE_CHECKER = {"bytes":54313,"sha256":"a6de6925299aaae5c2d11b73de6f15c9b5eae662f66613f669af6233150245fa"}
_common = (NATIVE / "common.py").read_bytes()
if {"bytes":len(_common),"sha256":hashlib.sha256(_common).hexdigest()} != COMMON:
    raise ValueError("complete own3963 common before import")
C = types.ModuleType("unified3963_consumer_custody")
C.__file__ = str(NATIVE / "common.py")
exec(compile(_common,C.__file__,"exec",dont_inherit=True,optimize=0),C.__dict__)


def run(output):
    inputs = C.Inputs()
    report = dict(schema="heptatorch.unified3963.actual-consumer-source.v1",
        status="FAIL_SOURCE", actual_CPython_SOURCE=True, actual_compiler=False,
        actual_linker=False, actual_native=False, actual_Torch=False,
        actual_image=None, old_image_qualification_transferred=False)
    try:
        inputs.bind(Path(__file__).resolve())
        inputs.bind(NATIVE / "common.py",COMMON)
        spec = C.contract(NATIVE_CONTRACT["sha256"],inputs)
        C.need(C.identity(inputs.bind(NATIVE / "contract.json",NATIVE_CONTRACT))
               == NATIVE_CONTRACT, "whole own3963 native template")
        C.need(spec["native_execution_enabled"] is False
               and spec["actual_source_qualification"] is None
               and spec["actual_native_image"] is None and spec["native_qualification"] is None,
               "this SOURCE gate cannot activate a native image")
        source = C.decode(inputs.bind(HERE / "contract.json",SOURCE_CONTRACT))
        checker = inputs.module(HERE / "check_source_imports.py",SOURCE_CHECKER,
                                "unified3963_full_source_checker_interface")
        checker.validate_contract(source)
        C.need(spec["candidate_source"] == source["source"]
               and spec["packing_strategy"] == source["packing_strategy"]
               and {k:spec["source_contract"][k] for k in ("bytes","sha256")} == SOURCE_CONTRACT
               and {k:spec["source_checker"][k] for k in ("bytes","sha256")} == SOURCE_CHECKER,
               "one entire SOURCE/native source and policy association")
        names = list(spec["local_inputs"])
        C.need(names == ["common.py","prepare.py","build.py","run.py","owned_entry.py",
               "observer.py","native_gate.py","state_copy_reference.py","state_copy_join.py",
               "portable.py","elf.py","probe.hepta","public.py","cases.json"],
               "all14 original native input roles in original order")
        modules, trees, raw_sources, rows = {}, {}, {}, []
        for name in names:
            raw = inputs.bind(NATIVE / name,spec["local_inputs"][name])
            raw_sources[name] = raw
            if name.endswith(".py"):
                tree = ast.parse(raw,filename=str(NATIVE / name))
                compile(tree,str(NATIVE / name),"exec",dont_inherit=True,optimize=0)
                module = inputs.module(NATIVE / name,spec["local_inputs"][name],
                                       "unified3963_source_" + name.replace(".","_"))
                trees[name],modules[name] = tree,module
                rows.append(dict(name=name,source=C.identity(raw),
                    top_level_definitions=[n.name for n in tree.body
                                           if isinstance(n,(ast.FunctionDef,ast.ClassDef))],
                    complete_compile_and_import=True,actual_entry_called=False))
        C.need(len(rows) == 12, "all12 complete native Python consumers compile and import")
        portable = modules["portable.py"]
        C.need(portable.LIMITS == {"source_bytes":1048576,"object_bytes":1048576,
            "functions":256,"blocks":2560,"blocks_per_function":256,"instructions":8192,
            "parameters":16,"results":3,"objects":64,"link_bytes":33554432,
            "image_bytes":16777216,"stack_path_bytes":8384512,
            "stack_bytes":8388608,"stack_reserve_bytes":4096},
            "unchanged complete compiler, object, image16 and stack limits")
        C.need(spec["packing_limits"] == {"functions":256,"blocks":2560,"instructions":8192}
               and spec["packing_strategy"]["legacy_heuristic"] == {
                   "functions":65,"blocks":1000,"instructions":3600,
                   "applies_to_this_strategy":False,"legacy_profiles_unchanged":True},
               "new reviewed strategy has no active old packing heuristic")
        common_tree = trees["common.py"]
        contract = next(n for n in common_tree.body
                        if isinstance(n,ast.FunctionDef) and n.name == "contract")
        selected = [node for node in ast.walk(contract)
            if isinstance(node,ast.Call) and isinstance(node.func,ast.Name)
            and node.func.id == "need" and len(node.args) == 2
            and isinstance(node.args[1],ast.Constant)
            and node.args[1].value == "exact own3963 unified contract and independent strategy; original hard bounds"]
        C.need(len(selected) == 1,"one complete actual contract predicate")
        predicate = compile(ast.Expression(selected[0].args[0]),"<actual-own3963-contract-predicate>",
                            "eval",dont_inherit=True,optimize=0)
        controls = []
        def exercise(label,edit,wanted):
            value = copy.deepcopy(spec)
            if edit is not None:
                edit(value)
            actual = eval(predicate,{"__builtins__":{}},{"value":value})
            C.need(type(actual) is bool and actual is wanted,"actual contract predicate " + label)
            controls.append(dict(name=label,expected=wanted,actual=actual,
                                 classification="NON_NATIVE_ACTUAL_SOURCE_PREDICATE"))
        exercise("exact-new-source-template",None,True)
        exercise("old-schema",lambda v:v.update(schema="heptatorch.main3908.linear-f64-native.v1"),False)
        exercise("old-profile",lambda v:v.update(profile="main3908-linear-f64-v1"),False)
        exercise("wrong-copy-opcode",lambda v:v.update(opcode=60201),False)
        exercise("missing-optimizer-state-opcode",lambda v:v.update(optimizer_opcodes=[60201]),False)
        exercise("wrong-wire-version",lambda v:v.update(wire_version=2),False)
        exercise("relaxed-external-cap",lambda v:v.update(strict_external_call_limit=32769),False)
        exercise("old65-definition-packing",lambda v:v["packing_limits"].update(functions=65),False)
        exercise("old1000-block-packing",lambda v:v["packing_limits"].update(blocks=1000),False)
        exercise("old3600-instruction-packing",lambda v:v["packing_limits"].update(instructions=3600),False)
        exercise("different-strategy",lambda v:v["packing_strategy"].update(name="old"),False)
        exercise("old-heuristic-active",lambda v:v["packing_strategy"]["legacy_heuristic"].update(
                 applies_to_this_strategy=True),False)
        class NoRead:
            def __init__(self):
                self.calls = 0
            def bind(self,*args,**kwargs):
                self.calls += 1
                raise AssertionError("SOURCE refusal touched an actual report")
        rejected = []
        for label,enabled,q in (("disabled",False,None),("missing-actual-source",True,None),
                                 ("empty-actual-source",True,{}),
                                 ("old-source-schema",True,{"schema":"heptatorch.linear3940.actual-source-qualification.v1"}),
                                 ("prior3960-source-schema",True,{"schema":"heptatorch.unified3960.actual-source-qualification.v1"})):
            value = copy.deepcopy(spec)
            value["native_execution_enabled"],value["actual_source_qualification"] = enabled,q
            reader = NoRead()
            try:
                modules["build.py"].source_admission(value,output,reader)
            except ValueError as error:
                C.need(reader.calls == 0,"refusal precedes all actual source/native reads")
                rejected.append(dict(name=label,classification="NON_NATIVE_INVALID_DESCRIPTOR",
                    rejected=True,actual_report_reads=0,error_type=type(error).__name__,message=str(error)))
            else:
                raise ValueError("unqualified native entry accepted " + label)
        C.need(len(controls) == 12 and len(rejected) == 5, "complete finite source control population")
        for name in ("prepare.py","build.py","native_gate.py"):
            value = raw_sources[name]
            C.need(b"linear3940" not in value and b"LINEAR3940" not in value
                   and b"43937" not in value and b"32758" not in value
                   and b"32765" not in value,"no active old-image consumer identity: " + name)
        for name in ("prepare.py","build.py","native_gate.py","run.py","owned_entry.py",
                     "observer.py","state_copy_reference.py","state_copy_join.py","elf.py"):
            C.need(COMMON["sha256"].encode() in raw_sources[name],
                   "each importer binds the one complete new common")
        C.need(spec["regression_population"] == {
            "state_copy_cases":50,"successful_shared_cases":36,"native_protocol_refusals":14,
            "AD_lifetime_cases":5,"native_cases_per_cold_image":55,"cold_images":2,
            "pinned_reference_cases":41,"complete_cross_execution_comparisons":82,
            "owned_entry_processes":17,"owned_entry_seed_sessions":2,
            "application_sessions":110,"independent_outer_supervised_phases":5,
            "cold_build_processes":130,"additional_joint_preparation_processes":2},
            "all original numerical, Owner and independent process populations retained")
        report.update(status="PASS_COMPLETE3963_CONSUMER_SOURCE_ONLY",
            source=source["source"],native_template=NATIVE_CONTRACT,
            complete_compile_import_rows=rows,actual_common_predicate=ast.dump(selected[0].args[0]),
            complete_contract_controls=controls,complete_disabled_admission_refusals=rejected,
            complete_original_limits=portable.LIMITS,packing_strategy=spec["packing_strategy"],
            complete_original_regression_population=spec["regression_population"],
            original_source_tools_not_started=True,native_qualification="HOLD")
        report["complete_inputs_after"] = inputs.recheck()
    except BaseException as error:
        report["complete_failure"] = dict(type=type(error).__name__,message=str(error),
                                         traceback=traceback.format_exc())
        raise
    finally:
        report["complete_inputs"] = inputs.rows
        C.write(output / "consumer-source-report.json",report)


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--output",type=Path,required=True)
    a = p.parse_args()
    output = a.output.absolute()
    C.need(output.resolve() == output and not output.exists(),"fresh SOURCE output")
    output.mkdir(parents=True)
    run(output)


if __name__ == "__main__":
    main()
