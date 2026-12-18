#!/usr/bin/env python3
"""Compose class-index NLL/CE over the entire immutable qualified3410 HIA source."""
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys

HERE=Path(__file__).resolve().parent
PARENT=dict(bytes=11156613,sha256="b1374c5f5a8f46588e9cbcc7e49e26a5e9f7ac24cb927cf776574b2024758b60")
WRAPPED=("cross_entropy_probs","partial_apply_node","partial_check_node","gradient_direct","command","incoming_describe","back_softmax_group")
PREFIX="classnll3410_"

def need(v,m):
    if not v:raise ValueError(m)
def pin(b):
    if isinstance(b,str):b=b.encode()
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    p=Path(p);a=p.lstat()
    need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,"ordinary single-link source")
    b=p.read_bytes();c=p.lstat()
    need(len(b)==a.st_size and all(getattr(a,k)==getattr(c,k)
         for k in ("st_dev","st_ino","st_mode","st_size","st_nlink","st_mtime_ns","st_ctime_ns")),
         "complete source stable during read")
    return b
def load(p,n):
    sp=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def source_inputs():
    lockraw=read(HERE/"source-lock.json");lock=json.loads(lockraw)
    need(lock["schema"]=="heptatorch.class-index-ce.complete-source-lock.v1","source lock schema")
    want={"basis-hia-dsl.py","basis-call-checker.py","basis-source-checker.py",
          "basis-ssa-slot-checker.py","basis-dense-builder.py","emit.py","integrate.py","compose.py","contract.json"}
    want.add("generator-derivation.json")
    want.update("predecessor/"+n for n in ("basis-hia-dsl.py","basis-call-checker.py","basis-source-checker.py",
        "basis-ssa-slot-checker.py","basis-dense-builder.py","emit.py","integrate.py","compose.py","contract.json","source-lock.json"))
    need(set(lock["files"])==want,"complete executable source closure including entire predecessor")
    inputs={"source-lock.json":lockraw}
    for n in sorted(want):
        b=read(HERE/n);need(pin(b)==lock["files"][n],"complete source pin: "+n);inputs[n]=b
    return inputs
def generator_inverse():
    derivation=json.loads(read(HERE/"generator-derivation.json"))
    need(derivation["schema"]=="heptatorch.class-index-ce.semantic-generator-inverse.v3","generator inverse schema")
    result={}
    for name,row in sorted(derivation["files"].items()):
        original=read(HERE/"predecessor"/name)
        current=read(HERE/name);recovered=current.decode()
        need(pin(original)==row["original"] and pin(current)==row["candidate"],"whole generator pins: "+name)
        for edit in reversed(row["edits"]):
            need(recovered.count(edit["after"])==edit["count"],"generator inverse multiplicity: "+name)
            recovered=recovered.replace(edit["after"],edit["before"])
        need(recovered.encode()==original,"complete previous generator recovered: "+name)
        result[name]=dict(original=pin(original),candidate=pin(current),edits=len(row["edits"]),whole_file_inverse=True)
    need(set(result)=={"emit.py","integrate.py","compose.py","contract.json"},"all four changed generator files")
    return result

def generate(parent):
    need(pin(parent)==PARENT,"complete immutable qualified3410 parent")
    generator_proof=generator_inverse()
    V2=load(HERE/"predecessor"/"compose.py","ce_preserved_complete_v2")
    V2.source_inputs()
    previous,previous_proof,_=V2.generate(parent)
    need(pin(previous)==dict(bytes=11218121,sha256="db0637b1c4e8611beb73dc95db65d9a15b706f2981307508b170ed97d1c13b5e"),
         "entire actual earlier source reproduced without qualification transfer")
    C=load(HERE/"basis-call-checker.py","ce_unchanged_call_checker")
    S=load(HERE/"basis-source-checker.py","ce_unchanged_source_checker")
    A=load(HERE/"basis-ssa-slot-checker.py","ce_unchanged_slot_checker")
    E=load(HERE/"emit.py","ce_kernel_emitter")
    I=load(HERE/"integrate.py","ce_whole_public_integration")
    B=load(HERE/"basis-dense-builder.py","ce_complete_original_dense_envelope")
    original_envelope=B.parse_source(parent)
    need(original_envelope["functions"]==3410,"entire original dense parent envelope")
    text=parent.decode();old=C.functions(text)
    need(len(old)==3410 and PREFIX not in text,"complete3410 functions and fresh namespace")
    for op in (63270,63271):
        need(('{"value":'+str(op)+'}') not in text,"fresh public opcode/graph kind")
    core=C.functions("\n".join(E.generate_core()))
    added,replaced,inverses=I.derive(old)
    need(len(core)==11 and not(set(core)&set(added)),"eleven source kernels disjoint from integration")
    new=dict(core,**added)
    need(len(new)==22 and set(replaced)==set(WRAPPED),"exact22 additions and seven whole replacements")
    candidate=text
    for name in WRAPPED:
        need(candidate.count(old[name])==1,"one complete original public body")
        candidate=candidate.replace(old[name],replaced[name],1)
    suffix="".join(new[n] for n in sorted(new))
    candidate+=suffix
    current=C.functions(candidate)
    need(len(current)==3432 and set(current)==set(old)|set(new),"entire3432 function census")
    dense=B.parse_source(candidate.encode())
    need(dense["functions"]==3432 and {n:b.decode() for n,b in dense["definitions"].items()}==current,"complete original dense parser consumes every source byte")
    for name in set(old)-set(WRAPPED):
        need(current[name]==old[name],"unchanged complete original function: "+name)
    for name,body in dict(new,**replaced).items():
        S.check_function(name,body.encode())
        need(A.highest_slot(body.encode())<=2047,"unchanged SSA capacity: "+name)
    external=C.check_calls(old,current)
    recovered=candidate[:-len(suffix)]
    need(candidate.endswith(suffix),"complete added suffix")
    for name in reversed(WRAPPED):
        need(recovered.count(replaced[name])==1,"one complete wrapper to invert")
        recovered=recovered.replace(replaced[name],old[name],1)
    need(recovered.encode()==parent,"whole candidate-to-parent inverse, all bytes")
    # Every alias carries its full predecessor body, with only declared edits.
    for row in inverses:
        b=current[row["derived"]]
        for e in reversed(row["edits"]):
            need(b.count(e["after"])==e["count"],"complete alias inverse multiplicity")
            b=b.replace(e["after"],e["before"])
        need(b==old[row["original"]],"entire original alias body recovered")
    evidence=dict(parent=PARENT,parent_functions=3410,candidate_functions=3432,
        candidate=pin(candidate),whole_parent_inverse=True,
        complete_dense_source_envelope=True,original_dense_builder=pin(read(HERE/"basis-dense-builder.py")),
        dense_envelope={k:dense[k] for k in ("functions","blocks","instructions")},
        semantic_repair=dict(previous_candidate=pin(previous),complete_previous_source_proof=previous_proof,
            whole_generator_inverses=generator_proof,old_native_results_transferred=False),
        unchanged_original_functions=len(old)-len(WRAPPED),
        added={n:pin(new[n]) for n in sorted(new)},
        replacements={n:dict(original=pin(old[n]),candidate=pin(replaced[n])) for n in WRAPPED},
        exact_alias_inverses=inverses,unchanged_external_dependencies=external,
        original_ssa_limit=2047,original_max_block_arguments=16,
        new_highest_ssa_slots={n:A.highest_slot(b.encode()) for n,b in sorted(dict(new,**replaced).items())},
        probability_target_original=pin(old["cross_entropy_probs"]),
        probability_target_alias=pin(current[PREFIX+"previous_cross_entropy_probs"]),
        complete_original_probability_body_inverse=True)
    return candidate.encode(),evidence,current

def verify_candidate(parent,candidate):
    expected,evidence,_=generate(parent)
    need(candidate==expected,"whole declared class-index candidate source")
    return evidence

def negative_controls(parent,candidate,current):
    cases=[]
    def reject(name,p,c):
        rejected=False;message=None
        try:verify_candidate(p,c)
        except (ValueError,UnicodeError) as e:rejected=True;message=str(e)
        need(rejected,"real malformed source rejected: "+name)
        cases.append(dict(name=name,status="REJECTED",error=message))
    reject("whole_parent_byte_corruption",parent[:-1]+b"X",candidate)
    def change(name,function,before,after):
        old=current[function];need(before in old and before!=after,"present negative-control target")
        broken=old.replace(before,after,1)
        reject(name,parent,candidate.replace(old.encode(),broken.encode(),1))
    change("probability_target_body_changed",PREFIX+"previous_cross_entropy_probs",
           '"function":"binary"','"function":"unary"')
    change("metadata_owner_slot_collision",PREFIX+"forward_reduced",
           '{"value":184}','{"value":192}')
    change("ignore_predicate_reversed",PREFIX+"labels_valid","compare.eq(","compare.ne(")
    change("cascade_rounding_order_changed",PREFIX+"forward_reduced",
           '"function":"native_softmax_exact_sub"','"function":"native_softmax_exact_add"')
    body=current[PREFIX+"nll"];start=body.index("block save_target(")
    at=body.index('"function":"saved_create"',start)
    corrupt=body[:at]+body[at:].replace('"function":"saved_create"','"function":"saved_copy"',1)
    reject("target_saved_version_removed",parent,candidate.replace(body.encode(),corrupt.encode(),1))
    change("first_gradient_loses_signed_zero","gradient_direct",'{"value":1}','{"value":0}')
    alias=current[PREFIX+"previous_command"]
    reject("missing_whole_original_command_alias",parent,candidate.replace(alias.encode(),b"",1))
    need(len(cases)==8,"all eight original new source negative controls")
    B=load(HERE/"basis-dense-builder.py","ce_actual_dense_separator_negative_control")
    at=candidate.index(current[PREFIX+"admit"].encode())
    damaged=candidate[:at]+b"\n"+candidate[at:]
    try:B.parse_source(damaged)
    except ValueError as e:
        need("unparsed HIA top-level bytes" in str(e),"actual original top-level envelope rejection")
        cases.append(dict(name="extra_top_level_function_separator",status="REJECTED",error=str(e)))
    else:raise ValueError("actual dense parser accepted an unparsed separator")
    need(len(cases)==9,"all original eight controls plus actual dense envelope corruption")
    change("fresh_computed_contribution_misclassified","incoming_describe",'{"value":2}','{"value":1}')
    change("IEEE_selected_nan_payload_discarded",PREFIX+"forward_reduced",
           '"function":"native_softmax_exact_sub"','"function":"subf"')
    change("rank1_probability_support_bypassed","cross_entropy_probs",
           '"function":"classnll3410_probability_rank1"','"function":"classnll3410_previous_cross_entropy_probs"')
    change("logarithmic_exp_nan_quieting_broken",PREFIX+"log_exp_payload","bit.or(","bit.xor(")
    change("logarithmic_fnma_finite_path_broken",PREFIX+"log_fnma",'"function":"fmaf"','"function":"addf"')
    need(len(cases)==14,"all nine source controls plus five concrete semantic corruptions")
    return cases

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "invoke Python -I -S -B")
    p=argparse.ArgumentParser(allow_abbrev=False)
    g=p.add_mutually_exclusive_group(required=True)
    g.add_argument("--parent",type=Path);g.add_argument("--parent-gzip",type=Path)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    inputs=source_inputs()
    parent_path=a.parent or a.parent_gzip;parent_input=read(parent_path)
    parent=gzip.decompress(parent_input) if a.parent_gzip else parent_input
    candidate,proof,current=generate(parent)
    controls=negative_controls(parent,candidate,current)
    V2=load(HERE/"predecessor"/"compose.py","ce_original_v2_controls")
    prior,_,prior_functions=V2.generate(parent)
    previous_controls=V2.negative_controls(parent,prior,prior_functions)
    a.output.mkdir(parents=True,exist_ok=False)
    out=a.output/"aggregate.hepta"
    with out.open("xb") as f:f.write(candidate)
    need(read(out)==candidate,"complete new aggregate readback")
    need(read(parent_path)==parent_input,"complete parent input unchanged")
    for n,b in inputs.items():need(read(HERE/n)==b,"complete executable source unchanged: "+n)
    report=dict(schema="heptatorch.class-index-cross-entropy.source.v1",
        status="PASS_COMPLETE_CLASS_INDEX_CE_SOURCE_ONLY",proof=proof,
        source_inputs={n:pin(b) for n,b in sorted(inputs.items())},
        parent_input=dict(path=str(parent_path),compressed=bool(a.parent_gzip),**pin(parent_input)),
        candidate=pin(candidate),negative_controls=controls,previous_original_negative_controls=previous_controls,
        source_revision=3,all_inputs_unchanged=True,
        native_compilation_executed=False,fixed_torch_reference_executed=False,
        numerically_qualified=False,full_pytorch_rewrite_complete=False)
    blob=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode()
    with (a.output/"source-admission.json").open("xb") as f:f.write(blob)
    need(read(a.output/"source-admission.json")==blob,"complete proof readback")
    print(json.dumps(dict(status=report["status"],candidate=pin(candidate),
        functions=3432,source_admission=pin(blob),negative_controls=len(controls))),flush=True)

if __name__=="__main__":main()
