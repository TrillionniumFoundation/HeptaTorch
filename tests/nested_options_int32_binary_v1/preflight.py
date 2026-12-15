#!/usr/bin/env python3
"""Execute complete binary source and original coordinator inverses before native construction."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CURRENT = ROOT / "tools/current_runtime"
OWN = (
    "tools/current_runtime/nested_options_int32_binary_v1/compose.py",
    "tools/current_runtime/nested_options_int32_binary_v1/derive.py",
    "tools/current_runtime/nested_options_int32_binary_v1/build.py",
    "tests/nested_options_int32_binary_v1/binding.py",
    "tests/nested_options_int32_binary_v1/preflight.py",
)
PARENT_PREFLIGHT = "tests/nested_options_int32_unary_v1/preflight.py"
PARENT_PREFLIGHT_SHA = "9b5c873f8b0653a1331135a2a8ce18e7cc17253d200180b3424f7b4e7e30b74b"


def need(ok, reason):
    if not ok:
        raise AssertionError(reason)


def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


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
        need(expected is None or all(fact[key]==value for key,value in expected.items()),
             "whole fixed source input "+str(path))
        need(inputs.setdefault(str(path),fact)==fact,"complete repeated source stable")
        return raw
    need({p.name for p in (CURRENT/"nested_options_int32_binary_v1").glob("*.py")}==
         {"compose.py","derive.py","build.py"} and
         {p.name for p in HERE.glob("*.py")}=={"binding.py","preflight.py"},
         "exact complete five-file source and artifact admission package")
    for relative in OWN:
        raw=capture(ROOT/relative)
        compile(ast.parse(raw,filename=relative),relative,"exec",dont_inherit=True,optimize=0)
    parent_raw=capture(args.parent_report)
    parent=json.loads(parent_raw)
    need(parent["schema"]=="heptatorch.nested-options-int32-unary.preflight.v1"
         and parent["status"]=="PASS_COMPLETE_UNARY_SOURCE_AST_AND_INVERSES"
         and parent["own_python_source_count"]==5
         and parent["unary_original_function_inverses"]==5
         and parent["existing_four_byte_helper_inverses"]==3
         and parent["rejected_unary_source_controls"]==7
         and parent["final_functions"]==2371 and parent["parent_functions"]==2366
         and parent["original_parent_source_controls_preserved"]
         and parent["entire_receiving_source_not_yet_composed"] and parent["source_only"]
         and parent["compiler_executed"] is parent["native_executed"] is
             parent["actual_Torch_executed"] is parent["runtime_qualified"] is False,
         "complete actual unary source preflight remains an independent required predecessor")
    for path,fact in parent["complete_inputs"].items():
        capture(path,fact)
    capture(ROOT/PARENT_PREFLIGHT,dict(sha256=PARENT_PREFLIGHT_SHA))
    composer=load(CURRENT/"nested_options_int32_binary_v1/compose.py","binary_complete_static_composer")
    for relative,pin in composer.MODULES.items():
        raw=capture(CURRENT/relative,dict(sha256=pin))
        compile(ast.parse(raw,filename=relative),relative,"exec",dont_inherit=True,optimize=0)
    patch=load(CURRENT/"rankn_int32_binary_v1/patch.py","binary_complete_static_native_patch")
    native=patch.check_sources()
    need(native["status"]=="PASS_COMPLETE_INT32_BINARY_SOURCE_INVERSES"
         and native["whole_original_function_inverses"]==4
         and native["existing_four_byte_helper_inverses"]==3
         and native["fixed_parent_helpers"]==33
         and native["rejected_source_control_count"]==7
         and native["prior_unary_source_control_count"]==7
         and native["old_I64_implementation_unchanged"]
         and native["complete_parent_reconstruction_required"]
         and not native["native_executed"] and not native["actual_Torch_executed"],
         "all complete original binary bodies and every binary/unary source control executed")
    for path,fact in native["inputs"].items():
        capture(path,fact)
    builder=load(CURRENT/"nested_options_int32_binary_v1/derive.py","binary_complete_builder_inverse")
    body,builder_proof=builder.derive()
    need(builder_proof["complete_original_source_inverse"] and len(builder_proof["edits"])==9
         and builder_proof["all_original_source_process_stream_and_two_cold_build_predicates_preserved"]
         and builder_proof["complete_original2371_parent_and_all_original_donors_reconstructed"],
         "entire complete original2371 builder and every predicate retained")
    compile(ast.parse(body,filename="complete-binary2375-builder"),
            "complete-binary2375-builder","exec",dont_inherit=True,optimize=0)
    binding=load(HERE/"binding.py","binary_complete_binding_inverse")
    need(binding.BINDING_DERIVATION["complete_original_source_inverse"]
         and len(binding.BINDING_DERIVATION["explicit_edits"])==12
         and binding.BINDING_DERIVATION["all_original_source_artifact_process_inode_and_cold_pair_predicates_preserved"]
         and binding.PROFILES=={"nestedint32binary_2375":{"functions":2375,"prefix":"hianestedint32binary"}}
         and composer.FUNCTIONS==2375 and composer.PARENT_FUNCTIONS==2371,
         "entire original2371 artifact reader and one exact2375 profile")
    compile(ast.parse(binding._derived,filename="complete-binary2375-binding"),
            "complete-binary2375-binding","exec",dont_inherit=True,optimize=0)
    for path,fact in inputs.items():
        need(identity(Path(path).read_bytes())==fact,"every complete preflight input unchanged")
    report=dict(schema="heptatorch.nested-options-int32-binary.preflight.v1",
        status="PASS_COMPLETE_BINARY_SOURCE_AST_AND_INVERSES",
        own_python_source_count=5,final_functions=2375,parent_functions=2371,
        original2371_preflight=identity(parent_raw),
        complete_builder_derivation=builder_proof,
        complete_binding_derivation=binding.BINDING_DERIVATION,
        complete_native_source_preflight=native,
        original_parent_source_controls_preserved=True,
        binary_original_function_inverses=4,existing_four_byte_helper_inverses=3,
        rejected_binary_source_controls=7,retained_unary_source_controls=7,complete_inputs=inputs,
        entire_receiving_source_not_yet_composed=True,source_only=True,
        compiler_executed=False,native_executed=False,actual_Torch_executed=False,
        runtime_qualified=False,full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({key:report[key] for key in
        ("status","own_python_source_count","binary_original_function_inverses",
         "rejected_binary_source_controls","retained_unary_source_controls")},sort_keys=True))


if __name__=="__main__":
    main()
