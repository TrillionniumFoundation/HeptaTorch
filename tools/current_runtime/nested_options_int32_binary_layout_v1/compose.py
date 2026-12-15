#!/usr/bin/env python3
"""Reconstruct frozen binary2375 and correct only the private Int32 byte-stride path."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CURRENT = HERE.parent
FUNCTIONS = 2378
PARENT_FUNCTIONS = 2375
PREFIX = "hianestedint32binarylayout"
ARGUMENTS = ("parent", "parent_admission")
MODULES = {
    "nested_options_int32_binary_v1/compose.py": "be480bdd21eb11c04a131c1d08b5796968f632eabbeaf32b36ca3a0f17cbca60",
    "rankn_int32_binary_layout_v1/patch.py": "c3f7943b8d35c6388825feb87bea4d9a32beb2422e7fee4b3856a183f3786301",
}


def need(ok, reason):
    if not ok:
        raise ValueError("complete nested Int32 binary layout: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path).resolve(strict=True)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary complete source")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_nlink", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and
         all(getattr(before, key) == getattr(after, key) for key in fields), "stable whole source input")
    return raw


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value



def compose(parent,parent_admission):
    paths={name:Path(path).resolve(strict=True)
           for name,path in zip(ARGUMENTS,(parent,parent_admission))}
    inputs={}
    def capture(path,expected=None):
        path=Path(path).resolve(strict=True)
        raw=read(path)
        fact=identity(raw)
        need(expected is None or all(fact[k]==v for k,v in expected.items()),
             "entire fixed source: "+str(path))
        need(inputs.setdefault(str(path),fact)==fact,"all repeated full inputs unchanged")
        return raw
    for path,pin in MODULES.items():
        capture(CURRENT/path,dict(sha256=pin))
    parent_raw=capture(paths["parent"])
    parent_proof=json.loads(capture(paths["parent_admission"]))
    need(parent_proof["schema"]=="heptatorch.nested-options-int32-binary.source.v1"
         and parent_proof["status"]=="PASS_COMPLETE_NESTED_OPTIONS_INT32_BINARY_SOURCE_INVERSES"
         and parent_proof["functions"]==PARENT_FUNCTIONS
         and parent_proof["prefix"]=="hianestedint32binary"
         and parent_proof["source"]==identity(parent_raw)
         and identity(parent_raw)["sha256"]==
             "6ef9da0805e89ec8ee556fddaeb8c985121dcd12861ea22b064d6a5fd0928ddd",
         "the complete exact actual frozen2375 source")
    previous=load(CURRENT/"nested_options_int32_binary_v1/compose.py",
                  "layout_complete_original_binary_parent")
    reproduced,reproduced_proof=previous.compose(
        *(Path(parent_proof["arguments"][name]) for name in previous.ARGUMENTS))
    need(reproduced==parent_raw and reproduced_proof==parent_proof
         and parent_proof["complete_parent_inverse"]
         and parent_proof["entire_original2371_and_all_ancestor_admissions_reexecuted"]
         and parent_proof["old_I64_binary_implementation_unchanged"]
         and parent_proof["all_prior_unary_bodies_and_command_unchanged"]
         and parent_proof["original_triangle_training_nested_AD_logical_factory_fill_lifetime_bodies_unchanged"],
         "all original2375/2371 and every original donor/source admission reproduced")
    for path,fact in parent_proof["inputs"].items():
        capture(path,fact)
    patch=load(CURRENT/"rankn_int32_binary_layout_v1/patch.py","layout_private_complete_source_patch")
    static=patch.check_sources()
    candidate,proof=patch.apply(parent_raw,PARENT_FUNCTIONS)
    need(static["status"]=="PASS_COMPLETE_INT32_BINARY_LAYOUT_SOURCE_INVERSES"
         and static["whole_original_function_inverses"]==4
         and static["rejected_source_control_count"]==12
         and static["complete_prior_binary_source"]["rejected_source_control_count"]==7
         and static["complete_prior_binary_source"]["prior_unary_source_control_count"]==7
         and static["original_current_I64_and_F32_bodies_unchanged"]
         and static["existing_C_byte_domain_gap_preserved"] and static["full_binary_contract"]=="HOLD"
         and proof["status"]=="PASS_COMPLETE_INT32_BINARY_LAYOUT_PARENT_AND_FUNCTION_INVERSES"
         and proof["parent"]==identity(parent_raw) and proof["source"]==identity(candidate)
         and proof["parent_functions"]==PARENT_FUNCTIONS and proof["functions"]==FUNCTIONS
         and proof["complete_parent_inverse"] and proof["unchanged_parent_functions"]==2374
         and len(proof["added_functions"])==3 and proof["changed_functions"]==["rankn_int32_binary_tensor"]
         and proof["new_opcodes"]==[] and proof["dtype_width"]==4 and proof["geometry_width"]==8
         and proof["original_current_I64_and_F32_bodies_unchanged"]
         and proof["original_command_constructor_fill_input_and_output_ownership_unchanged"]
         and proof["existing_C_byte_domain_gap_preserved"] and proof["full_binary_contract"]=="HOLD",
         "exact private32 stride correction with full original finite-domain and ownership predicates")
    for receipt in (static,proof):
        for path,fact in receipt["inputs"].items():
            capture(path,fact)
    capture(Path(__file__).resolve())
    for path,fact in inputs.items():
        need(identity(read(path))==fact,"all complete original source inputs remain unchanged")
    report=dict(schema="heptatorch.nested-options-int32-binary-layout.source.v1",
        status="PASS_COMPLETE_NESTED_OPTIONS_INT32_BINARY_LAYOUT_SOURCE_INVERSES",
        functions=FUNCTIONS,prefix=PREFIX,source=identity(candidate),source_sha256=identity(candidate)["sha256"],
        arguments={name:str(path) for name,path in paths.items()},
        parent=identity(parent_raw),parent_functions=PARENT_FUNCTIONS,
        parent_admission=identity(read(paths["parent_admission"])),complete_parent_inverse=True,
        entire_original2375_and_all_ancestor_admissions_reexecuted=True,
        complete_layout_static_preflight=static,complete_layout_source_inverse=proof,
        added_functions=proof["added_functions"],changed_parent_functions=proof["changed_functions"],
        unchanged_parent_functions=2374,native_binary_layout_imported_functions=3,
        native_binary_layout_changed_existing_functions=1,
        original_current_I64_and_F32_bodies_unchanged=True,
        original_command_constructor_fill_input_and_output_ownership_unchanged=True,
        all_prior_unary_bodies_and_command_unchanged=True,
        original_triangle_training_nested_AD_logical_factory_fill_lifetime_bodies_unchanged=True,
        opcode=150,protocol_version=1,actions={"1":"add","2":"sub","3":"mul"},
        dtype_id=7,dtype_width=4,geometry_width=8,same_dtype_no_gradient_only=True,
        existing_C_byte_domain_gap_preserved=True,full_binary_contract="HOLD",
        required_same_image_tests=parent_proof["required_same_image_tests"],
        inputs=inputs,source_only=True,native_built=False,native_executed=False,actual_Torch_executed=False,
        finite_populations_executed_on_this_image=False,old_image_evidence_transferred=False,
        runtime_qualified=False,full_pytorch_rewrite_complete=False)
    return candidate,report


def main():
    need(__debug__,"all original source assertions enabled")
    parser=argparse.ArgumentParser(description=__doc__)
    for name in (*ARGUMENTS,"output"):
        parser.add_argument("--"+name.replace("_","-"),type=Path,required=True)
    args=parser.parse_args()
    source,report=compose(args.parent,args.parent_admission)
    args.output.mkdir(parents=True,exist_ok=False)
    (args.output/"aggregate.hepta").write_bytes(source)
    (args.output/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    need(read(args.output/"aggregate.hepta")==source,"entire emitted complete source readback")
    print(json.dumps({key:report[key] for key in ("status","functions","source")},sort_keys=True))


if __name__=="__main__":
    main()
