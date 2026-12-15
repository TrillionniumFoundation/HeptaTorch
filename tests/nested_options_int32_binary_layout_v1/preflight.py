#!/usr/bin/env python3
"""Check all original2375 and new private32 layout source/cold entry inverses."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
CURRENT=ROOT/"tools/current_runtime"
OWN=[
    "tools/current_runtime/nested_options_int32_binary_layout_v1/compose.py",
    "tools/current_runtime/nested_options_int32_binary_layout_v1/derive.py",
    "tools/current_runtime/nested_options_int32_binary_layout_v1/build.py",
    "tests/nested_options_int32_binary_layout_v1/binding.py",
    "tests/nested_options_int32_binary_layout_v1/preflight.py"
]
PARENT_PREFLIGHT="tests/nested_options_int32_binary_v1/preflight.py"
PARENT_PREFLIGHT_SHA="930b97aea068ccf6b174a2c6b42dd193be0fc5ad8d216ae58b27dad35c11a846"


def need(ok,reason):
    if not ok:
        raise AssertionError(reason)


def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value



def workflow_inverse(capture):
    ledger=json.loads(capture(CURRENT/"nested_options_int32_binary_layout_v1/workflow-edits.json"))
    need(ledger["schema"]=="heptatorch.int32-binary-layout.cold-workflow-inverse.v1"
         and ledger["original_path"]==".github/workflows/hia-nested-options-int32-binary.yml"
         and ledger["derived_path"]==".github/workflows/hia-nested-options-int32-binary-layout.yml"
         and ledger["original"]["sha256"]=="617e1ac2cfdefc8d018e18b4ce261329753df499bce7208029a81aed23fb9d7c",
         "the whole original2375 cold workflow is fixed independently")
    original=capture(ROOT/ledger["original_path"],ledger["original"])
    derived=original
    for row in ledger["edits"]:
        before,after,count=row["before"].encode(),row["after"].encode(),row["count"]
        need(before!=after and type(count) is int and count>0 and derived.count(before)==count,
             "every exact original cold-workflow substitution")
        derived=derived.replace(before,after)
    inverse=derived
    for row in reversed(ledger["edits"]):
        before,after,count=row["before"].encode(),row["after"].encode(),row["count"]
        need(inverse.count(after)==count,"every full cold-workflow inverse edit")
        inverse=inverse.replace(after,before)
    need(inverse==original and capture(ROOT/ledger["derived_path"],ledger["derived"])==derived
         and sum(line.lstrip().startswith(b"assert ") for line in original.splitlines())==ledger["original_assertions"]==240
         and sum(line.lstrip().startswith(b"assert ") for line in derived.splitlines())==ledger["derived_assertions"]
         and ledger["all_original_source_cold_archive_and_failure_predicates_retained"]
         and ledger["no_numerical_qualification_transferred"],
         "the entire new workflow reverses to all240 original cold/source assertions")
    return ledger


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "unoptimized isolated Python without site or bytecode")
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-report",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    inputs={}
    def capture(path,expected=None):
        path=Path(path).resolve(strict=True)
        raw=path.read_bytes()
        fact=identity(raw)
        need(expected is None or all(fact[k]==v for k,v in expected.items()),
             "whole fixed source input: "+str(path))
        need(inputs.setdefault(str(path),fact)==fact,"complete repeated source stable")
        return raw
    need({p.name for p in (CURRENT/"nested_options_int32_binary_layout_v1").glob("*.py")}==
         {"compose.py","derive.py","build.py"} and
         {p.name for p in HERE.glob("*.py")}=={"binding.py","preflight.py"},
         "complete five-entry source and cold-admission census")
    for relative in OWN:
        raw=capture(ROOT/relative)
        compile(ast.parse(raw,filename=relative),relative,"exec",dont_inherit=True,optimize=0)
    workflow_proof=workflow_inverse(capture)
    parent_raw=capture(args.parent_report)
    parent=json.loads(parent_raw)
    need(parent["schema"]=="heptatorch.nested-options-int32-binary.preflight.v1"
         and parent["status"]=="PASS_COMPLETE_BINARY_SOURCE_AST_AND_INVERSES"
         and parent["own_python_source_count"]==5 and parent["binary_original_function_inverses"]==4
         and parent["existing_four_byte_helper_inverses"]==3
         and parent["rejected_binary_source_controls"]==7 and parent["retained_unary_source_controls"]==7
         and parent["final_functions"]==2375 and parent["parent_functions"]==2371
         and parent["original_parent_source_controls_preserved"]
         and parent["entire_receiving_source_not_yet_composed"] and parent["source_only"]
         and parent["compiler_executed"] is parent["native_executed"] is
             parent["actual_Torch_executed"] is parent["runtime_qualified"] is False,
         "all actual original2375 source checks remain the independent required predecessor")
    for path,fact in parent["complete_inputs"].items():
        capture(path,fact)
    capture(ROOT/PARENT_PREFLIGHT,dict(sha256=PARENT_PREFLIGHT_SHA))
    composer=load(CURRENT/"nested_options_int32_binary_layout_v1/compose.py","layout_complete_static_composer")
    for relative,pin in composer.MODULES.items():
        raw=capture(CURRENT/relative,dict(sha256=pin))
        compile(ast.parse(raw,filename=relative),relative,"exec",dont_inherit=True,optimize=0)
    patch=load(CURRENT/"rankn_int32_binary_layout_v1/patch.py","layout_complete_static_native_patch")
    native=patch.check_sources()
    need(native["status"]=="PASS_COMPLETE_INT32_BINARY_LAYOUT_SOURCE_INVERSES"
         and native["whole_original_function_inverses"]==4
         and native["rejected_source_control_count"]==12
         and native["complete_prior_binary_source"]["rejected_source_control_count"]==7
         and native["complete_prior_binary_source"]["prior_unary_source_control_count"]==7
         and native["original_current_I64_and_F32_bodies_unchanged"]
         and native["existing_C_byte_domain_gap_preserved"] and native["full_binary_contract"]=="HOLD"
         and native["complete_parent_reconstruction_required"]
         and not native["native_executed"] and not native["actual_Torch_executed"],
         "all whole source inverses and the exact finite-domain correction")
    for path,fact in native["inputs"].items():
        capture(path,fact)
    builder=load(CURRENT/"nested_options_int32_binary_layout_v1/derive.py","layout_complete_builder_inverse")
    body,builder_proof=builder.derive()
    need(builder_proof["complete_original_source_inverse"] and len(builder_proof["edits"])==9
         and builder_proof["all_original_source_process_stream_and_two_cold_build_predicates_preserved"]
         and builder_proof["complete_original2375_parent_and_all_original_donors_reconstructed"],
         "all original2375 cold-builder predicates and complete source derivation")
    compile(ast.parse(body,filename="complete-private-layout2378-builder"),
            "complete-private-layout2378-builder","exec",dont_inherit=True,optimize=0)
    binding=load(HERE/"binding.py","layout_complete_binding_inverse")
    need(binding.BINDING_DERIVATION["complete_original_source_inverse"]
         and len(binding.BINDING_DERIVATION["explicit_edits"])==12
         and binding.BINDING_DERIVATION["all_original_source_artifact_process_inode_and_cold_pair_predicates_preserved"]
         and binding.PROFILES=={"nestedint32binarylayout_2378":{
             "functions":2378,"prefix":"hianestedint32binarylayout"}}
         and composer.FUNCTIONS==2378 and composer.PARENT_FUNCTIONS==2375,
         "all original2375 artifact predicates and one exact2378 source/cold profile")
    compile(ast.parse(binding._derived,filename="complete-private-layout2378-binding"),
            "complete-private-layout2378-binding","exec",dont_inherit=True,optimize=0)
    for path,fact in inputs.items():
        need(identity(Path(path).read_bytes())==fact,"every complete preflight input unchanged")
    report=dict(schema="heptatorch.nested-options-int32-binary-layout.preflight.v1",
        status="PASS_COMPLETE_BINARY_LAYOUT_SOURCE_AST_AND_INVERSES",
        own_python_source_count=5,final_functions=2378,parent_functions=2375,
        original2375_preflight=identity(parent_raw),complete_builder_derivation=builder_proof,
        complete_original_workflow_inverse=workflow_proof,
        complete_binding_derivation=binding.BINDING_DERIVATION,complete_native_source_preflight=native,
        original_parent_source_controls_preserved=True,layout_original_function_inverses=4,
        rejected_layout_source_controls=12,retained_binary_source_controls=7,
        retained_unary_source_controls=7,complete_inputs=inputs,
        existing_C_byte_domain_gap_preserved=True,full_binary_contract="HOLD",
        entire_receiving_source_not_yet_composed=True,source_only=True,
        compiler_executed=False,native_executed=False,actual_Torch_executed=False,
        runtime_qualified=False,full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({key:report[key] for key in
        ("status","own_python_source_count","layout_original_function_inverses",
         "rejected_layout_source_controls","retained_binary_source_controls","full_binary_contract")},
         sort_keys=True))


if __name__=="__main__":
    main()
