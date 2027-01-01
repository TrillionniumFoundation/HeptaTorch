#!/usr/bin/env python3
"""Derive a loop-local admitted-descriptor getter without altering old getters.

The new helper requires a live descriptor admitted by the public version-4 path,
matching dtype, and the existing immutable-metadata/data-only-write discipline.
This source relation does not prove that entire external Owner invariant.
"""
import argparse,hashlib,importlib.util,json,os,re,resource,signal,time
from pathlib import Path
PARENT=(15746672,"577bfb1a88e76cf8246364745e6c7273f98ecf5e65da07c51e352e33339a13ec")
HELPER=(1399,"509d3363a1ea17e1c63668c872ae2355648e597d888bb3918adc3397230f12df")
GEN=(14148,"b0df94068ffb9a9884a1c14611e6db07c9e1172b7c1dfbf55f01285aa14a7bb3")
VM=(7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c")
SELECTED={"r56_sgd_rankn_fill_v4":2,"r56_sgd_rankn_scale_tensor_v4":1,
 "r56_sgd_rankn_add_new_v4":2,"r56_sgd_rankn_add_tensor_v4":2}
FN=re.compile(rb"^fn (\w+)\([^\n]*\) -> [\s\S]*?^end\n",re.M)
def need(ok,label):
    if not ok:raise AssertionError(label)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def fixed(p,w):
    b=p.read_bytes();need((len(b),hashlib.sha256(b).hexdigest())==w,"whole fixed "+str(p));return b
def enc(x):return (json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def funcs(b):
    ms=list(FN.finditer(b));d={m[1].decode():m[0].decode() for m in ms};need(len(d)==len(ms),"unique functions");return d
def save(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
    need(p.read_bytes()==b,"full output readback");return pin(b)
def module(p,name):
    s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for n in ("parent","helper","generator","vm","output"):ap.add_argument("--"+n,type=Path,required=True)
    a=ap.parse_args();resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
    signal.alarm(120);os.nice(max(0,19-os.nice(0)));started=time.monotonic()
    raw=fixed(a.parent,PARENT);helper=fixed(a.helper,HELPER);gen=fixed(a.generator,GEN);vm=fixed(a.vm,VM)
    old=funcs(raw);need(len(old)==4501,"complete parent population")
    new_name="r56_sgd_rankn_admitted_get_v4";h=funcs(helper)
    need(set(h)=={new_name} and new_name not in old,"one distinct helper")
    G=module(a.generator,"frozen_full_source_generator");M=module(a.vm,"frozen_original_vm")
    changes={};relations=[]
    pattern=re.compile(r'call\(([^)\n]+)\) \{"function":"r56_sgd_rankn_get_v4"\}')
    for name,count in SELECTED.items():
        before=old[name];matches=list(pattern.finditer(before));need(len(matches)==count,"all original exact getter sites")
        edits=[];after=before
        for m in matches:
            args=m[1].split(",");need(len(args)==3 and args[0]=="element_s" and args[-1]=="element_index","exact element loop operands")
            frm=m[0];to='call('+m[1]+',element_dtype) {"function":"'+new_name+'"}'
            need(after.count(frm)==1,"unique full call replacement");after=after.replace(frm,to,1)
            edits.append(dict(before=frm,after=to,count=1))
        inverse=after
        for e in reversed(edits):
            need(inverse.count(e["after"])==1,"exact inverse occurrence");inverse=inverse.replace(e["after"],e["before"],1)
        need(inverse==before and G.signature(before)==G.signature(after),"full original ABI/body inverse")
        changes[name]=after;relations.append(dict(function=name,before=before,after=after,edits=edits,before_pin=pin(before.encode()),after_pin=pin(after.encode()),whole_inverse_equal=True))
    changed=dict(old);changed.update(changes);changed.update(h)
    full=raw
    for name,body in changes.items():
        need(full.count(old[name].encode())==1,"full old body occurs once");full=full.replace(old[name].encode(),body.encode(),1)
    suffix=b"\n"+helper;full+=suffix
    need(funcs(full)==changed and len(changed)==4502,"whole current function census")
    recovered=full[:-len(suffix)]
    for name,body in reversed(list(changes.items())):recovered=recovered.replace(body.encode(),old[name].encode(),1)
    need(recovered==raw,"entire full-source inverse")
    signatures={}
    for n,t in changed.items():
        hd=M.HEAD.fullmatch(t.splitlines()[0]);need(hd is not None,"complete signatures")
        signatures[n]=([x.split(":")[1] for x in M.args(hd[2])],M.args(hd[3]))
    parsed={n:M.parse(t) for n,t in {**changes,**h}.items()}
    typed=G.validate_typed(parsed,signatures)
    callers={}
    for n,t in changed.items():
        hits=re.findall(r'"function":"'+new_name+r'"',t)
        if hits:callers[n]=len(hits)
    need(callers==SELECTED and sum(callers.values())==7,"only the seven exact new loop sites")
    need(changed["r56_sgd_rankn_get_v4"]==old["r56_sgd_rankn_get_v4"],"original defensive getter preserved")
    for n in ("sgd_scalar64_command_v1","r56_sgd_rankn_command_v4","r56_sgd_rankn_step_v4","r56_sgd_rankn_node_valid_v4","r56_sgd_rankn_pair_valid_v4","r56_sgd_rankn_make_v4"):
        need(changed[n]==old[n],"whole public admission and allocation body unchanged")
    before_ext=set(re.findall(r'"function":"(\w+)"',raw.decode()))-set(old)
    after_ext=set(re.findall(r'"function":"(\w+)"',full.decode()))-set(changed)
    need(before_ext==after_ext,"no new external source cut")
    a.output.mkdir(parents=True,exist_ok=False)
    save(a.output/"runtime.candidate.hepta",full);save(a.output/"ADMITTED_GET.hepta",helper)
    save(a.output/"COMPLETE_RELATIONS.json",enc(dict(parent=pin(raw),candidate=pin(full),relations=relations,appended_helper=dict(source=helper.decode(),pin=pin(helper)),whole_runtime_inverse_equal=True)))
    save(a.output/"TYPED_SSA.json",enc(typed))
    roots=["sgd_scalar64_command_v1","r56_sgd_rankn_command_v4","r56_sgd_rankn_step_v4","r56_sgd_rankn_node_valid_v4","r56_sgd_rankn_pair_valid_v4","r56_sgd_rankn_make_v4","r56_sgd_rankn_get_v4","u1524_rankn_fill_address","rankn_checked_linear_offset","typed_load"]
    save(a.output/"PUBLIC_ADMISSION_AND_ADDRESS_BODIES.json",enc({n:dict(source=old[n],pin=pin(old[n].encode())) for n in roots}))
    report=dict(schema="heptatorch.rankn-sgd.admitted-get-source-relation.v1",status="PASS_EXACT_SOURCE_RELATION_ONLY",parent=pin(raw),candidate=pin(full),
        original_functions=4501,candidate_functions=4502,whole_old_functions_unchanged=4497,modified_functions=sorted(changes),
        new_function=new_name,new_helper_callers=callers,old_public_and_defensive_getter_bytes_unchanged=True,
        whole_runtime_inverse_equal=True,no_new_external_cuts=True,
        private_helper_requires_admitted_live_descriptor_matching_dtype=True,
        original_per_element_count_storage_offset_shape_and_address_checks_retained=True,
        all_domain_Owner_metadata_immutability_proved=False,arbitrary_direct_helper_call_equivalence_claimed=False,
        HIA_model_executed=False,native_executed=False,Torch_executed=False,
        full_SOURCE_admission=False,Owner_qualification=False,new_declaration_qualification=False,
        elapsed_seconds=time.monotonic()-started,resources=dict(CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),AS=list(resource.getrlimit(resource.RLIMIT_AS)),aggregate_cgroup_enforced=False))
    save(a.output/"REPORT.json",enc(report));signal.alarm(0);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
