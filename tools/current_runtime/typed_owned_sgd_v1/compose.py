#!/usr/bin/env python3
"""Compose the explicitly scoped owned Half/BFloat16 SGD successor."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE=Path(__file__).resolve().parent
PARENT_SHA="d7b20a8b3d5e8be8a624177733eb0f260b6ea24999b7838ded006b870c910d58"
PARENT_FUNCTIONS=2210
RESULT_FUNCTIONS=2260
HEADER=b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FUNCTION=re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n",re.M)
CALL=re.compile(rb'"function"\s*:\s*"([A-Za-z_][A-Za-z0-9_]*)"')
CHANGED={"owned_optimizer_command","optimizer_audit_record","u1542_rankn_adview_base_valid",
         "tb220_bound_base_layout","rankn_descriptor_valid"}

def need(ok,message):
    if not ok: raise ValueError(message)

def identity(raw): return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def read(path,pin=None):
    path=Path(path);a=path.lstat()
    need(stat.S_ISREG(a.st_mode),"complete ordinary input: "+str(path))
    raw=path.read_bytes();b=path.lstat()
    key=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
    need(key(a)==key(b) and len(raw)==a.st_size,"stable complete input: "+str(path))
    need(pin is None or identity(raw)["sha256"]==pin,"fixed complete input: "+str(path))
    return raw

def functions(raw,header=False):
    matches=list(FUNCTION.finditer(raw));out={m[1].decode():m[0] for m in matches}
    need(len(matches)==len(out)==len(re.findall(rb"^fn ",raw,re.M)),"complete unique function census")
    cursor=matches[0].start() if matches else 0
    if header: need(raw[:cursor]==HEADER,"fixed aggregate header")
    else: need(cursor==0,"no unaudited function prefix")
    for m in matches:
        need(m.start()==cursor,"no unparsed HIA bytes")
        cursor=m.end()
    need(cursor==len(raw),"no unparsed HIA suffix")
    return out

def check_ssa(name,raw):
    assigns=re.findall(rb"^  (\w+):\w+ =",raw,re.M)
    params=[p.split(b":",1)[0] for row in re.findall(rb"^block \w+\(([^\n]*)\)$",raw,re.M)
            for p in row.split(b",") if p]
    need(len(assigns+params)==len(set(assigns+params)),"unique SSA definitions: "+name)
    blocks={m[1]:(len(m[2].split(b",")) if m[2] else 0)
            for m in re.finditer(rb"^block (\w+)\(([^\n]*)\)$",raw,re.M)}
    for line in raw.splitlines():
        if line.startswith((b"  branch ",b"  jump ")):
            for m in re.finditer(rb"(\w+)\(([^)]*)\)",line):
                need(m[1] in blocks and (len(m[2].split(b",")) if m[2] else 0)==blocks[m[1]],
                     "declared block target arity: "+name)

def module(name):
    spec=importlib.util.spec_from_file_location("typed_owned_"+name,HERE/(name+".py"))
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value);return value

def external(fs):
    return sorted({m[1].decode() for b in fs.values() for m in CALL.finditer(b)}-set(fs))

def compose(parent):
    parent=Path(parent).absolute();raw=read(parent,PARENT_SHA);before=functions(raw,True)
    need(len(before)==PARENT_FUNCTIONS and not any(n.startswith("tosgd_") for n in before),
         "exact disjoint 2210 parent")
    expected={"compose.py","derive.py","emit.py","kernels.hepta","changes.hepta"}
    sources={str(parent):identity(raw)}
    for name in expected:
        path=HERE/name;sources[str(path)]=identity(read(path))
    lock=read(HERE/"upstream-source-lock.json")
    sources[str(HERE/"upstream-source-lock.json")]=identity(lock)
    upstream=json.loads(lock)
    need(upstream["torch_git"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and set(upstream["files"])=={"upstream/BinaryOpsKernel.cpp","upstream/LICENSE"},
         "fixed actual reference source and complete upstream file census")
    for name,row in upstream["files"].items():
        body=read(HERE/name,row["sha256"])
        need(len(body)==row["bytes"],"complete upstream source extent")
        sources[str(HERE/name)]=identity(body)
    need({p.name for p in HERE.glob("*.hepta")}=={"kernels.hepta","changes.hepta"},"entire authored HIA census")
    emitter=module("emit");derived=module("derive")
    authored,changed=emitter.build()
    need(authored.encode()==read(HERE/"kernels.hepta") and changed.encode()==read(HERE/"changes.hepta"),
         "complete emitter identity for all authored HIA")
    added=functions(authored.encode());replaced=functions(changed.encode())
    need(len(added)==21 and set(replaced)==CHANGED,"exact authored helper and shared-function scope")
    copies,proof=derived.derive(before)
    need(len(copies)==29 and not set(added)&set(copies),"all complete inherited adaptations")
    added.update(copies)
    need(not set(added)&set(before) and len(added)==50,"exact disjoint fifty additions")
    candidate=raw
    for name,body in replaced.items():
        need(candidate.count(before[name])==1,"one complete replaced parent body")
        candidate=candidate.replace(before[name],body,1)
    tail=b"".join(added.values());candidate+=tail
    after=functions(candidate,True)
    need(len(after)==RESULT_FUNCTIONS and set(after)==set(before)|set(added),"complete successor census")
    need({n for n in before if before[n]!=after[n]}==CHANGED,"all other parent bodies unchanged")
    need(external(before)==external(after),"no new external runtime dependencies")
    for name,body in {**replaced,**added}.items():check_ssa(name,body)

    inverse=candidate[:-len(tail)]
    for name,body in reversed(list(replaced.items())):
        need(inverse.count(body)==1,"one complete inverse replacement")
        inverse=inverse.replace(body,before[name],1)
    need(inverse==raw,"entire byte-for-byte parent inverse")
    for name in ("optimizer_create","optimizer_step","optimizer_drop","optimizer_zero","optimizer_sgd_element",
                 "optimizer_new_momentum","optimizer_plan_group","optimizer_commit_group",
                 "optimizer_audit_entry","sgd_optimizer_audit_record","private_tensor","private_tensor_retain",
                 "private_tensor_release","graph_collect","gradient_binding","gradient_unbind","ua_family",
                 "tsgd229_command","tsgd229_update","tsgd229_value","tb220_backward","tb221_backward"):
        need(before[name]==after[name],"unchanged inherited function: "+name)
    for path,row in sources.items():need(identity(read(path))==row,"producer inputs unchanged")
    report=dict(schema="heptatorch.typed-owned-sgd.source.v1",status="PASS_COMPLETE_SOURCE_INVERSE",
        parent=identity(raw),source=identity(candidate),source_sha256=identity(candidate)["sha256"],
        parent_functions=PARENT_FUNCTIONS,functions=RESULT_FUNCTIONS,added_functions=list(added),
        changed_parent_functions=sorted(CHANGED),unchanged_parent_functions=PARENT_FUNCTIONS-len(CHANGED),
        complete_parent_inverse=True,complete_derived_function_inverses=True,derivations=proof,
        input_files=sources,new_opcodes=[],existing_opcodes=list(range(71,80)),optimizer_algorithm_kind=3,
        old_optimizer_kinds_0_1_2_preserved=True,ua_family_removed=False,
        dtype_ids=[5,6],ranks=dict(minimum=5,maximum=64),numel=dict(minimum=0,maximum=262144),
        dense_offset_zero_only=True,real_zero_length_momentum_state=True,
        mathematical_domain=dict(foreach=False,fused=False,differentiable=False,
            dampening=0,weight_decay=0,nesterov=False,maximize=False,
            learning_rate="finite nonnegative F32 wire; inherited typed-alpha admission",
            momentum="finite nonnegative F32 wire; original scalar opmath multiplication"),
        momentum=dict(first_clone_preserves_raw_bits=True,first_version=0,
            independent_typed_multiply_then_add=True,later_version_increment=2,
            none_gradient_preserves_parameter_and_state=True),
        native_executed=False,actual_torch_executed=False,runtime_qualified=False,full_pytorch_rewrite_complete=False)
    return candidate,report

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--parent",required=True,type=Path)
    parser.add_argument("--output",required=True,type=Path);args=parser.parse_args()
    need(not args.output.exists(),"fresh output directory")
    source,report=compose(args.parent);args.output.mkdir(parents=True)
    (args.output/"aggregate.hepta").write_bytes(source)
    (args.output/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:report[k] for k in ("status","parent_functions","functions","source_sha256",
                                         "complete_parent_inverse","optimizer_algorithm_kind")}))
if __name__=="__main__":main()

