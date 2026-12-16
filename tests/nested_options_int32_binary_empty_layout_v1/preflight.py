#!/usr/bin/env python3
"""Check every complete2378 predecessor and the width4 empty-layout source/cold extension."""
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
    "tools/current_runtime/nested_options_int32_binary_empty_layout_v1/compose.py",
    "tools/current_runtime/nested_options_int32_binary_empty_layout_v1/derive.py",
    "tools/current_runtime/nested_options_int32_binary_empty_layout_v1/build.py",
    "tests/nested_options_int32_binary_empty_layout_v1/binding.py",
    "tests/nested_options_int32_binary_empty_layout_v1/preflight.py"
]
PARENT_PREFLIGHT="tests/nested_options_int32_binary_layout_v1/preflight.py"
PARENT_PREFLIGHT_SHA="1c640e66bc6cf0129a4ffe995f89766123d4b7e2b68ff5dd4d5844efcd2d9760"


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



def main_guard(raw,label):
    tree=ast.parse(raw,filename=label)
    guards=[node for node in tree.body if isinstance(node,ast.If)
            and isinstance(node.test,ast.Compare) and len(node.test.ops)==1
            and isinstance(node.test.ops[0],ast.Eq)
            and isinstance(node.test.left,ast.Name) and node.test.left.id=="__name__"
            and len(node.test.comparators)==1
            and isinstance(node.test.comparators[0],ast.Constant)
            and node.test.comparators[0].value=="__main__"]
    need(len(guards)==1 and any(isinstance(node,ast.Call) and
         ((isinstance(node.func,ast.Name) and node.func.id=="main") or
          (isinstance(node.func,ast.Attribute) and node.func.attr=="main"))
         for statement in guards[0].body for node in ast.walk(statement)),
         "the complete directly executed CLI reaches its main: "+label)
    return True


def workflow_inverse(capture):
    ledger=json.loads(capture(CURRENT/"nested_options_int32_binary_empty_layout_v1/workflow-edits.json"))
    need(ledger["schema"]=="heptatorch.int32-binary-empty-layout.cold-workflow-inverse.v1"
         and ledger["original_path"]==".github/workflows/hia-nested-options-int32-binary-layout.yml"
         and ledger["derived_path"]==".github/workflows/hia-nested-options-int32-binary-empty-layout.yml"
         and ledger["original"]["sha256"]=="fd930fa42078eb96d94ce3de8bc707c8c4939da42b6afecd8ec40e4d36618dcd",
         "the whole original2378 cold workflow is fixed independently")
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
         and sum(line.lstrip().startswith(b"assert ") for line in original.splitlines())==ledger["original_assertions"]==289
         and sum(line.lstrip().startswith(b"assert ") for line in derived.splitlines())==ledger["derived_assertions"]
         and ledger["all_original_source_cold_archive_and_failure_predicates_retained"]
         and ledger["no_numerical_qualification_transferred"],
         "the entire new workflow reverses to all289 original cold/source assertions")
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
    need({p.name for p in (CURRENT/"nested_options_int32_binary_empty_layout_v1").glob("*.py")}==
         {"compose.py","derive.py","build.py"} and
         {p.name for p in HERE.glob("*.py")}=={"binding.py","preflight.py"},
         "complete five-entry source and cold-admission census")
    for relative in OWN:
        raw=capture(ROOT/relative)
        compile(ast.parse(raw,filename=relative),relative,"exec",dont_inherit=True,optimize=0)
        if relative.endswith(("/compose.py","/build.py","/preflight.py")):
            main_guard(raw,relative)
    workflow_proof=workflow_inverse(capture)
    parent_raw=capture(args.parent_report)
    parent=json.loads(parent_raw)
    need(parent["schema"]=="heptatorch.nested-options-int32-binary-layout.preflight.v1"
         and parent["status"]=="PASS_COMPLETE_BINARY_LAYOUT_SOURCE_AST_AND_INVERSES"
         and parent["own_python_source_count"]==5 and parent["layout_original_function_inverses"]==4
         and parent["rejected_layout_source_controls"]==12
         and parent["retained_binary_source_controls"]==parent["retained_unary_source_controls"]==7
         and parent["final_functions"]==2378 and parent["parent_functions"]==2375
         and parent["original_parent_source_controls_preserved"]
         and parent["existing_C_byte_domain_gap_preserved"] and parent["full_binary_contract"]=="HOLD"
         and parent["entire_receiving_source_not_yet_composed"] and parent["source_only"]
         and parent["compiler_executed"] is parent["native_executed"] is
             parent["actual_Torch_executed"] is parent["runtime_qualified"] is False,
         "the entire frozen2378 source preflight remains the required independent predecessor")
    for path,fact in parent["complete_inputs"].items():
        capture(path,fact)
    capture(ROOT/PARENT_PREFLIGHT,dict(sha256=PARENT_PREFLIGHT_SHA))
    composer=load(CURRENT/"nested_options_int32_binary_empty_layout_v1/compose.py","layout_complete_static_composer")
    for relative,pin in composer.MODULES.items():
        raw=capture(CURRENT/relative,dict(sha256=pin))
        compile(ast.parse(raw,filename=relative),relative,"exec",dont_inherit=True,optimize=0)
    patch=load(CURRENT/"rankn_int32_binary_empty_layout_v1/patch.py","empty_layout_complete_static_native_patch")
    native=patch.check_sources()
    prior=native["complete_previous_source_check"]
    need(native["status"]=="PASS_COMPLETE_INT32_BINARY_EMPTY_LAYOUT_SOURCE_INVERSES"
         and native["whole_original_function_inverses"]==3
         and native["rejected_source_control_count"]==12
         and prior["rejected_source_control_count"]==12
         and prior["complete_prior_binary_source"]["rejected_source_control_count"]==7
         and prior["complete_prior_binary_source"]["prior_unary_source_control_count"]==7
         and native["whole_original_I64_and_F32_bodies_unchanged"]
         and native["nonempty_whole_original_suffix_preserved"]
         and native["empty_C_extension_source_present"]
         and native["full_binary_contract"]=="HOLD_PENDING_COMPLETE_ACTUAL_BOUNDARY_AND_PARENT_POPULATIONS"
         and native["complete_parent_reconstruction_required"] and not native["parent_reconstructed_here"]
         and not native["native_executed"] and not native["actual_Torch_executed"],
         "every complete empty-layout inverse and all inherited source controls")
    for path,fact in native["inputs"].items():
        capture(path,fact)
    builder=load(CURRENT/"nested_options_int32_binary_empty_layout_v1/derive.py","layout_complete_builder_inverse")
    body,builder_proof=builder.derive()
    need(builder_proof["complete_original_source_inverse"] and len(builder_proof["edits"])==9
         and builder_proof["all_original_source_process_stream_and_two_cold_build_predicates_preserved"]
         and builder_proof["complete_original2378_parent_and_all_original_donors_reconstructed"],
         "all original2378 cold-builder predicates and complete source derivation")
    compile(ast.parse(body,filename="complete-private-empty-layout2379-builder"),
            "complete-private-empty-layout2379-builder","exec",dont_inherit=True,optimize=0)
    main_guard(body,"complete-private-empty-layout2379-builder")
    binding=load(HERE/"binding.py","layout_complete_binding_inverse")
    need(binding.BINDING_DERIVATION["complete_original_source_inverse"]
         and len(binding.BINDING_DERIVATION["explicit_edits"])==12
         and binding.BINDING_DERIVATION["all_original_source_artifact_process_inode_and_cold_pair_predicates_preserved"]
         and binding.PROFILES=={"nestedint32binaryemptylayout_2379":{
             "functions":2379,"prefix":"hianestedint32binaryemptylayout"}}
         and composer.FUNCTIONS==2379 and composer.PARENT_FUNCTIONS==2378,
         "all original2378 artifact predicates and one exact2379 source/cold profile")
    compile(ast.parse(binding._derived,filename="complete-private-empty-layout2379-binding"),
            "complete-private-empty-layout2379-binding","exec",dont_inherit=True,optimize=0)
    main_guard(binding._derived,"complete-private-empty-layout2379-binding")
    for path,fact in inputs.items():
        need(identity(Path(path).read_bytes())==fact,"every complete preflight input unchanged")
    report=dict(schema="heptatorch.nested-options-int32-binary-empty-layout.preflight.v1",
        status="PASS_COMPLETE_BINARY_EMPTY_LAYOUT_SOURCE_AST_AND_INVERSES",
        own_python_source_count=5,complete_cli_entrypoints_checked=5,final_functions=2379,parent_functions=2378,
        original2378_preflight=identity(parent_raw),complete_builder_derivation=builder_proof,
        complete_original_workflow_inverse=workflow_proof,
        complete_binding_derivation=binding.BINDING_DERIVATION,complete_native_source_preflight=native,
        original_parent_source_controls_preserved=True,empty_layout_original_function_inverses=3,
        rejected_empty_layout_source_controls=12,retained_layout_source_controls=12,
        retained_binary_source_controls=7,retained_unary_source_controls=7,complete_inputs=inputs,
        existing_C_byte_domain_gap_preserved=False,empty_C_extension_source_present=True,
        nonempty_whole_original_suffix_preserved=True,
        full_binary_contract="HOLD_PENDING_COMPLETE_ACTUAL_BOUNDARY_AND_PARENT_POPULATIONS",
        entire_receiving_source_not_yet_composed=True,source_only=True,
        compiler_executed=False,native_executed=False,actual_Torch_executed=False,
        runtime_qualified=False,full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({key:report[key] for key in
        ("status","own_python_source_count","empty_layout_original_function_inverses",
         "rejected_empty_layout_source_controls","retained_layout_source_controls","full_binary_contract")},
         sort_keys=True))


if __name__=="__main__":
    main()
