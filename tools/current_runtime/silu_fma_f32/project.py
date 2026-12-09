#!/usr/bin/env python3
"""Repair the CPU SiLU fused backward factor over the preserved layout1015 source."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys

HERE=Path(__file__).resolve().parent
RUNTIME=HERE.parent
ROOT=RUNTIME.parents[1]
PARENT="054be2642f7d3528b3f72aa0642cbaf8663a57e0be290827da85ff4e5c36e53c"
FIXED858="6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
BASE_PROJECT="9514450009980290b150802be6bf4af734765410ea707a904ac94f5f4ea0ea55"
BASE_CONTRACT="0f7e19c90eed5452c9f916455e65b51b1449c38dea54fcf0ac64ec9669b94bf6"
FUNCTIONS=1015
WIRE=65548
GRAPH=69
FUNCTION="native_f32_silu_backward_word"
HELPER="fmaf"
CHANGED={FUNCTION}
BEFORE=b'''  product:u64 = call(input,complement) {"function":"mulf"}
  factor:u64 = call(one,product) {"function":"addf"}
'''
AFTER=b'''  factor:u64 = call(input,complement,one) {"function":"fmaf"}
'''
SITES=((FUNCTION,BEFORE,AFTER),)
_BASE=None


def sha(raw):return hashlib.sha256(raw).hexdigest()


def need(value,message):
    if not value:raise ValueError(message)


def base():
    global _BASE
    path=RUNTIME/"silu_layout_f32/project.py"
    raw=path.read_bytes()
    need(sha(raw)==BASE_PROJECT,"complete preserved layout1015 projector")
    if _BASE is None:
        spec=importlib.util.spec_from_file_location("silu_fma_preserved_layout1015",path)
        value=importlib.util.module_from_spec(spec)
        sys.modules[spec.name]=value
        exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
        _BASE=value
    _BASE.read(path,BASE_PROJECT)
    _BASE.read(path.with_name("source-contract.json"),BASE_CONTRACT)
    return _BASE


def read(path,expected=None):return base().read(path,expected)


def bodies(raw):return base().bodies(raw)


def replace(raw,before,after):
    need(raw.count(before)==1,"exact unique complete source adaptation")
    return raw.replace(before,after,1)


def calls(raw):
    return set(re.findall(rb'"function":"([A-Za-z0-9_]+)"',raw))


def contract():
    need(__debug__ and not sys.flags.optimize,"all source assertions enabled")
    c=json.loads(read(HERE/"source-contract.json"))
    need(c["schema"]=="heptatorch.silu-fma-f32.source-contract.v1"
         and c["parent_source_sha256"]==PARENT and c["functions"]==FUNCTIONS
         and c["changed_functions"]==sorted(CHANGED) and c["added_functions"]==[],
         "exact one-function fused-factor successor contract")
    return c


def verify_inputs(repository=ROOT):
    need(repository==ROOT,"one physical repository")
    old=base()
    watched=old.verify_inputs()
    for name,digest in (("project.py",BASE_PROJECT),("source-contract.json",BASE_CONTRACT)):
        path=RUNTIME/"silu_layout_f32"/name
        watched[path]=old.read(path,digest)
    local={"project.py","source_controls.py","build_pair.py","seal.py","README.md","oracle-contract.json"}
    c=contract()
    need(set(c["local_inputs"])==local,"all and only fixed successor source roles")
    for name,digest in c["local_inputs"].items():watched[HERE/name]=old.read(HERE/name,digest)
    watched[HERE/"source-contract.json"]=old.read(HERE/"source-contract.json")
    return watched


def construct(parent):
    need(sha(parent)==PARENT,"entire preserved layout1015 source")
    old=bodies(parent)
    need(len(old)==FUNCTIONS and HELPER in old,"all original1015 functions and existing native F32 FMA")
    changed=replace(old[FUNCTION],BEFORE,AFTER)
    candidate=replace(parent,old[FUNCTION],changed)
    actual=bodies(candidate)
    need(list(actual)==list(old) and {name for name in old if actual[name]!=old[name]}==CHANGED,
         "only one complete body changes without adding or reordering any function")
    need(calls(candidate)==calls(parent),"complete existing native call domain is unchanged")
    need(replace(candidate,changed,replace(changed,AFTER,BEFORE))==parent,
         "complete preserved layout1015 byte inverse")
    return candidate


def recover_parent(candidate):
    rows=bodies(candidate)
    need(len(rows)==FUNCTIONS,"all1015 complete candidate functions")
    parent=replace(candidate,rows[FUNCTION],replace(rows[FUNCTION],AFTER,BEFORE))
    need(sha(parent)==PARENT and construct(parent)==candidate,
         "entire parent identity and independent complete successor reconstruction")
    return parent


def apply_extension(parent):
    candidate=construct(parent)
    need(sha(candidate)==contract()["source_sha256"],"sealed complete fused-factor source")
    return candidate


def verify_parent(parent,candidate):
    need(apply_extension(parent)==candidate and recover_parent(candidate)==parent,
         "both whole-source directions")
    old,actual=bodies(parent),bodies(candidate)
    return dict(schema="heptatorch.silu-fma-f32.source-proof.v1",status="PASS_SOURCE_ONLY",
        parent_source_sha256=PARENT,source_sha256=sha(candidate),functions=FUNCTIONS,
        changed_functions=sorted(CHANGED),added_functions=[],original_functions_unchanged=1014,
        changed_original_function_sha256={FUNCTION:sha(old[FUNCTION])},
        complete_parent_byte_inverse=True,complete_original_function_order_preserved=True,
        existing_fmaf_helper_sha256=sha(actual[HELPER]),existing_fmaf_helper_unchanged=True,
        fused_factor="fmaf(input, float32(1-sigmoid), float32(1))",
        operand_order_and_other_rounding_unchanged=True,forward_unchanged=True,
        contribution_layout_and_reservation_unchanged=True,graph_operation=GRAPH,
        all_previous_failures_preserved=True,numerical_qualification_transferred=False,
        native_execution_performed=False,full_pytorch_rewrite_complete=False)


def project(fixed858):
    need(sha(fixed858)==FIXED858,"complete fixed858 source")
    return apply_extension(base().project(fixed858))


def verify_complete(fixed858,candidate):
    parent=recover_parent(candidate)
    inherited=base().verify_complete(fixed858,parent)
    need(inherited["complete_source_inverse_chain_verified"],"whole original858-to-layout1015 chain")
    proof=verify_parent(parent,candidate)
    proof.update(inherited_layout_source_proof=inherited,complete_source_inverse_chain_verified=True)
    return proof


def verify_source(candidate,bind):
    watched=verify_inputs()
    for path,raw in watched.items():need(bind(path,sha(raw))==raw,"complete physically bound source closure")
    parent=recover_parent(candidate)
    proof=verify_parent(parent,candidate)
    canonical800,inherited=base().verify_source(parent,bind)
    need(inherited["whole_actual_to_original800_source_chain_verified"]
         and inherited["source_sha256"]==PARENT,"whole preserved layout1015-to-original800 source chain")
    for path,raw in watched.items():
        need(read(path)==bind(path,sha(raw))==raw,"all complete source inputs reread unchanged")
    proof.update(inherited_layout_source_proof=inherited,whole_actual_to_original800_source_chain_verified=True,
        canonical800_source_sha256=sha(canonical800),historical_native_PASS_transferred=False)
    return canonical800,proof


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("parent-source","fixed858-source","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    args=parser.parse_args()
    watched=verify_inputs()
    parent=read(args.parent_source.resolve(strict=True),PARENT)
    fixed=read(args.fixed858_source.resolve(strict=True),FIXED858)
    candidate=apply_extension(parent)
    proof=verify_complete(fixed,candidate)
    args.output.mkdir(parents=True,exist_ok=False)
    (args.output/"aggregate.hepta").write_bytes(candidate)
    (args.output/"projection.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
    subprocess.run([sys.executable,"-I","-S","-B",str(RUNTIME/"partition.py"),
        "--runtime",str(args.output/"aggregate.hepta"),"--name","native-silu-fma-f32",
        "--prefix","silufma1015","--output",str(args.output/"source")],check=True)
    need(all(read(path)==raw for path,raw in watched.items()),"all complete projection inputs unchanged")
    print(json.dumps(dict(status=proof["status"],source_sha256=sha(candidate),functions=FUNCTIONS)),flush=True)


if __name__=="__main__":main()
