#!/usr/bin/env python3
"""Repair LeakyReLU owned-contribution geometry over complete immutable1009.

Only graph62 layout description and its existing reservation predicate change.
The scalar/vector phase stays input-first, exactly as fixed PyTorch.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path, PurePosixPath
import stat
import subprocess
import sys

HERE=Path(__file__).resolve().parent
RUNTIME=HERE.parent
REPOSITORY=RUNTIME.parents[1]
PARENT="5bdff662d4e4b77d360f67c8e634d1c09430b42748c1a18924e31a21bb3acec7"
PARENT_PROJECT="ae047a3ad9414f49aa48db937dfcbe70f03a5f9de5fa054e0bd0f7c57501a419"
FIXED858="6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
FUNCTIONS=1010
DESCRIBE="to_original_incoming_describe"
RESERVE="scalar_previous_incoming_mark_preserve_targets"
HELPER="native_parameterized_leaky_incoming_layout"
CHANGED=(DESCRIBE,RESERVE)
ADDED=(HELPER,)
ENVELOPE=b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
HOOK_BEFORE=b'  branch elu_graph_match elu_layout(v0,v1) elu_passthrough(v0,v1,v2,v3,v8,v11,v33)\n'
HOOK_AFTER=b'''  leaky_graph_operation:u64 = const() {"value":62}
  leaky_graph_match:bool = compare.eq(v11,leaky_graph_operation)
  branch leaky_graph_match leaky_layout(v0,v1) leaky_existing(v0,v1,v2,v3,v8,v11,v33,elu_graph_match)
block leaky_layout(leaky_s:mutbuf,leaky_parent:u64)
  leaky_destination:u64 = const() {"value":3856}
  leaky_result:u64 = call(leaky_s,leaky_parent,leaky_destination) {"function":"native_parameterized_leaky_incoming_layout"}
  ret(leaky_result)
block leaky_existing(lxs:mutbuf,lxp:u64,lxt:u64,lxi:u64,lxd:u64,lxo:u64,lxr:bool,lxe:bool)
  branch lxe elu_layout(lxs,lxp) elu_passthrough(lxs,lxp,lxt,lxi,lxd,lxo,lxr)
'''
RESERVE_BEFORE=b'  v63:bool = bool.or(elu_preserve_previous,elu_preserve_selected)\n'
RESERVE_AFTER=b'''  leaky_preserve_previous:bool = bool.or(elu_preserve_previous,elu_preserve_selected)
  leaky_preserve_graph:u64 = const() {"value":62}
  leaky_preserve_selected:bool = compare.eq(v61,leaky_preserve_graph)
  v63:bool = bool.or(leaky_preserve_previous,leaky_preserve_selected)
'''

def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(value,message):
    if not value:raise ValueError("LeakyReLU layout source: "+message)
def read(path,expected=None):
    path=Path(path)
    need(path.is_absolute() and path.resolve(strict=True)==path,"canonical physical source path")
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"ordinary single-link source")
    raw=path.read_bytes();after=path.lstat()
    identity=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    need(identity(before)==identity(after),"source changed while reading")
    need(expected is None or sha(raw)==expected,"exact source identity: "+str(path))
    return raw
def contract():
    need(__debug__ and not sys.flags.optimize,"assertions remain enabled")
    c=json.loads(read(HERE/"source-contract.json"))
    need(c["schema"]=="heptatorch.parameterized-leaky-layout-f32.source-contract.v1"
         and c["parent_source_sha256"]==PARENT and c["parent_functions"]==1009
         and c["functions"]==FUNCTIONS and c["changed_functions"]==list(CHANGED)
         and c["added_functions"]==list(ADDED)
         and c["backward_operand_order"]==["saved_input","incoming_gradient"]
         and c["numerical_qualification_transferred"] is False,
         "complete sealed layout-only successor contract")
    return c
def parent_module():
    path=RUNTIME/"canonical1009_activations/project.py"
    raw=read(path,PARENT_PROJECT)
    spec=importlib.util.spec_from_file_location("leaky_layout_original1009",path)
    p=importlib.util.module_from_spec(spec)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),p.__dict__)
    return p
def verify_inputs(repository=REPOSITORY):
    need(repository==REPOSITORY,"actual repository root")
    values=parent_module().verify_inputs()
    values[HERE/"source-contract.json"]=read(HERE/"source-contract.json")
    for relative,digest in contract()["repository_inputs"].items():
        parsed=PurePosixPath(relative)
        need(not parsed.is_absolute() and str(parsed)==relative and parsed.parts
             and not {".",".."} & set(parsed.parts),"repository-relative pin")
        path=REPOSITORY/relative;raw=read(path,digest)
        need(path not in values or values[path]==raw,"identical shared source")
        values[path]=raw
    return values
def helper():
    c=contract();old=read(RUNTIME/"parameterized_elu_layout_f32/incoming_layout.hepta",
                         "e8c4a0cf223b2d99165a5e734bc9a47fc96ff1f1746a154358e10ded4bc7c88e")
    before=b'call(gs,gp,gg,gi) {"function":"native_gradient_mul_axis_order"}'
    after=b'call(gs,gp,gi,gg) {"function":"native_gradient_mul_axis_order"}'
    need(old.count(b"native_parameterized_elu_incoming_layout")==1 and old.count(before)==1,
         "complete fixed helper and one iterator-order site")
    expected=old.replace(b"native_parameterized_elu_incoming_layout",HELPER.encode(),1).replace(before,after,1)
    actual=read(HERE/"incoming_layout.hepta",c["incoming_layout_sha256"])
    need(actual==expected,"whole helper inverse; LeakyReLU input-first iterator")
    return actual
def _assemble(parent):
    p=parent_module()
    need(sha(parent)==PARENT,"entire immutable1009 predecessor")
    old=p.bodies(parent)
    need(len(old)==1009 and HELPER not in old,"exact1009 body census")
    rows=dict(old)
    rows[DESCRIBE]=p.once(old[DESCRIBE],HOOK_BEFORE,HOOK_AFTER,"graph62 owned-layout branch")
    rows[RESERVE]=p.once(old[RESERVE],RESERVE_BEFORE,RESERVE_AFTER,"graph62 reservation predicate")
    added=helper()
    need(set(p.bodies(ENVELOPE+added))=={HELPER},"one complete private helper")
    rows[HELPER]=added
    need(len(rows)==FUNCTIONS and tuple(list(rows)[-1:])==ADDED
         and {name for name in old if rows[name]!=old[name]}==set(CHANGED),
         "exactly two changed and one added function")
    candidate=ENVELOPE+b"".join(rows.values())
    restored=dict(rows);del restored[HELPER]
    for name in CHANGED:restored[name]=old[name]
    need(ENVELOPE+b"".join(restored.values())==parent,"complete byte-exact1009 inverse")
    need(rows["native_parameterized_leaky_backward"]==old["native_parameterized_leaky_backward"]
         and rows["native_parameterized_leaky_phase"]==old["native_parameterized_leaky_phase"],
         "entire LeakyReLU backward and scalar/vector phase stay unchanged")
    return candidate,dict(schema="heptatorch.parameterized-leaky-layout-f32.source.v1",
        status="SOURCE_CHECKED_NATIVE_NOT_RUN",source_sha256=sha(candidate),functions=FUNCTIONS,
        parent_source_sha256=PARENT,parent_functions=1009,unchanged_parent_functions=1007,
        changed_functions=list(CHANGED),added_functions=list(ADDED),
        changes={name:dict(before_sha256=sha(old[name]),after_sha256=sha(rows[name])) for name in CHANGED},
        additions={HELPER:sha(added)},whole_source_inverse_verified=True,
        all_other_parent_bodies_byte_identical=True,
        backward_operand_order=["saved_input","incoming_gradient"],
        contribution_layout_operand_order=["saved_input","incoming_gradient"],
        contribution_storage_kind=2,graph_operation=62,
        prior_ELU_Hard_Shrink_kernel_bodies_preserved=True,native_execution_performed=False,
        numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
def recover_parent(candidate):
    c=contract();p=parent_module()
    need(sha(candidate)==c["source_sha256"],"actual complete sealed1010 candidate")
    rows=p.bodies(candidate)
    need(len(rows)==FUNCTIONS and tuple(list(rows)[-1:])==ADDED,"complete ordered1010 census")
    need(rows[HELPER]==helper(),"exact private added body")
    del rows[HELPER]
    for name,before,after in ((DESCRIBE,HOOK_BEFORE,HOOK_AFTER),(RESERVE,RESERVE_BEFORE,RESERVE_AFTER)):
        need(sha(rows[name])==c["changes"][name]["after_sha256"],"complete changed body")
        rows[name]=p.once(rows[name],after,before,name)
        need(sha(rows[name])==c["changes"][name]["before_sha256"],"complete recovered body")
    parent=ENVELOPE+b"".join(rows.values())
    need(sha(parent)==PARENT,"every original1009 byte recovered")
    return parent
def admit(parent,candidate):
    expected,proof=_assemble(parent);c=contract()
    need(candidate==expected and all(proof[k]==c[k] for k in ("source_sha256","changes","additions")),
         "complete production-source admission")
    need(recover_parent(candidate)==parent,"public whole-source inverse")
    return proof
def apply_extension(parent):
    watched=verify_inputs();candidate,_=_assemble(parent);admit(parent,candidate)
    need(all(read(path)==raw for path,raw in watched.items()),"all full source inputs unchanged")
    return candidate
def verify_complete(fixed858,candidate):
    parent=recover_parent(candidate)
    ancestry=parent_module().verify_complete(fixed858,parent)
    proof=admit(parent,candidate)
    need(ancestry["complete_source_inverse_chain_verified"],"complete original858-to1009 chain")
    proof.update(inherited1009_source_proof=ancestry,complete_source_inverse_chain_verified=True)
    return proof
def verify_source(candidate,bind):
    watched=verify_inputs()
    for path,raw in watched.items():need(bind(path,sha(raw))==raw,"complete binder bytes")
    parent=recover_parent(candidate)
    canonical,ancestry=parent_module().verify_source(parent,bind)
    proof=admit(parent,candidate)
    need(ancestry["whole_actual_to_original800_source_chain_verified"]
         and ancestry["numerical_qualification_transferred"] is False,"source-only canonical800 ancestry")
    for path,raw in watched.items():need(read(path)==bind(path,sha(raw))==raw,"full tail source reread")
    proof.update(complete_parent_source_ancestry=ancestry,
        whole_actual_to_original800_source_chain_verified=True,
        canonical800_source_sha256=sha(canonical),historical_native_PASS_transferred=False)
    return canonical,proof
def project(fixed858):return apply_extension(parent_module().project(fixed858))
def verify(fixed858,candidate):return verify_complete(fixed858,candidate)
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    for name in ("parent-source","fixed858-source","output"):ap.add_argument("--"+name,type=Path,required=True)
    a=ap.parse_args();parent=read(a.parent_source.resolve(strict=True),PARENT)
    fixed=read(a.fixed858_source.resolve(strict=True),FIXED858)
    candidate=apply_extension(parent);proof=verify_complete(fixed,candidate)
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/"aggregate.hepta").write_bytes(candidate)
    (a.output/"projection.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
    subprocess.run([sys.executable,"-I","-S","-B",str(RUNTIME/"partition.py"),
        "--runtime",str(a.output/"aggregate.hepta"),"--name","parameterized-leaky-layout-f32",
        "--prefix","leakylayout","--output",str(a.output/"source")],check=True)
    print(json.dumps(dict(status=proof["status"],source_sha256=sha(candidate),functions=FUNCTIONS)),flush=True)
if __name__=="__main__":main()
