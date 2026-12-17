#!/usr/bin/env python3
"""Compose native Half/BFloat16 matmul from a complete frozen HIA parent."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat
import sys
HERE=Path(__file__).resolve().parent
PARENT="7e705dbbde2821c274bb280577ad750c7591ca08ab553cd59b6b193468550147"
PREFIX="typedmm_lowrank_"
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):
    if isinstance(raw,str):raw=raw.encode()
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    path=Path(path);a=path.lstat()
    need(stat.S_ISREG(a.st_mode) and not path.is_symlink() and a.st_nlink==1,"ordinary single-link input")
    raw=path.read_bytes();b=path.lstat()
    need(all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")) and len(raw)==a.st_size,"complete stable input")
    return raw
def functions(source):
    rows=list(re.finditer(r"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n",source,re.M))
    result={m[1]:m[0] for m in rows}
    need(len(result)==len(rows),"all native function names unique")
    return result
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual -I -S -B")
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--parent",required=True,type=Path);p.add_argument("--output",required=True,type=Path)
    a=p.parse_args()
    plan_raw=read(HERE/"source-plan.json");plan=json.loads(plan_raw)
    raw=read(a.parent);source=raw.decode();old=functions(source)
    need(pin(raw)["sha256"]==PARENT and pin(raw)=={k:plan["parent"][k] for k in ("bytes","sha256")},"exact whole frozen parent")
    need(len(old)==plan["parent"]["functions"]==2781 and PREFIX not in source,"complete original function census")
    for name,expected in plan["helper_pins"].items():need(pin(old[name])==expected,"whole original helper "+name)
    kernel_raw=read(HERE/"kernels.hepta")
    need(pin(kernel_raw)==plan["kernels"],"complete fixed HIA addition")
    generated=functions(kernel_raw.decode())
    need(set(generated)=={"matmul",PREFIX+"half_valid",PREFIX+"half_new",PREFIX+"half_tensor",PREFIX+"bf16_valid",PREFIX+"bf16_new",PREFIX+"bf16_tensor",PREFIX+"point"},"all and only new native kernels")
    clone_proofs=[]
    for row in plan["clones"]:
        body=generated[row["name"]]
        for e in reversed(row["edits"]):
            need(body.count(e["after"])==e["count"],"every complete clone inverse occurrence")
            body=body.replace(e["after"],e["before"])
        need(body==old[row["original_name"]],"entire original geometry/validation/allocation body")
        clone_proofs.append(dict(original_name=row["original_name"],name=row["name"],whole_inverse=True))
    wrapper=generated["matmul"]
    previous=old["matmul"].replace("fn matmul(","fn "+PREFIX+"previous(",1)
    suffix=previous+"".join(body for name,body in generated.items() if name!="matmul")
    gate_plan=plan["gate"];before=gate_plan["before"];after=gate_plan["after"]
    need(old["command_argument"].count(before)==1 and after not in old["command_argument"],"one dtype-specific opcode32 gate")
    gate=old["command_argument"].replace(before,after,1)
    complete=source.replace(old["matmul"],wrapper,1).replace(old["command_argument"],gate,1)+suffix
    inverse=complete[:-len(suffix)].replace(gate,old["command_argument"],1).replace(wrapper,old["matmul"],1)
    need(inverse.encode()==raw,"entire parent restored byte for byte")
    current=functions(complete)
    need(len(current)==2789 and len(current)==len(old)+plan["added_functions"],"exact complete successor function census")
    need(all(current[n]==b for n,b in old.items() if n not in ("matmul","command_argument")),"all 2779 other original functions unchanged")
    need(all(current[n]==old[n] for n in old if n.startswith("f64matmul2781_")),"all seven F64 kernels unchanged")
    need(current[PREFIX+"previous"].replace("fn "+PREFIX+"previous(","fn matmul(",1)==old["matmul"],"complete original matmul retained")
    need(pin(complete)=={k:plan["successor"][k] for k in ("bytes","sha256")},"exact full successor identity")
    added_calls=set(re.findall(r'"function":"([^"]+)"',wrapper+suffix))
    need(added_calls<=set(current),"all emitted native dependencies resolve to whole functions")
    out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
    (out/"aggregate.hepta").write_bytes(complete.encode())
    (out/"complete-delta.hepta").write_bytes((wrapper+gate+suffix).encode())
    report=dict(schema="heptatorch.typed-matmul2789.source.v1",status="PASS_COMPLETE_SOURCE_INVERSE",
        parent=dict(path=str(a.parent),**pin(raw),functions=2781),source=pin(complete),functions=2789,
        added_functions=8,original_functions_unchanged=2779,complete_parent_inverse=True,
        cloned_original_bodies=clone_proofs,all_seven_f64_helpers_unchanged=True,
        whole_previous_matmul_body_retained=True,dtypes=[5,6],ranks=[1,2,3,4],
        arithmetic="sequential native F32 mulf/addf; one native final rounding to input dtype",
        source_inputs={str(HERE/"source-plan.json"):pin(plan_raw),str(HERE/"kernels.hepta"):pin(kernel_raw),str(Path(__file__).resolve()):pin(read(__file__))},
        command_argument_only_dtype5_dtype6_opcode32=True,global_validators_modified=False,
        new_descriptor_fields=False,new_opcode=False,requires_grad_matmul_supported=False,
        higher_rank_matmul_changed=False,native_compiled=False,native_executed=False,
        numeric_or_Torch_qualification=False,full_pytorch_rewrite_complete=False)
    (out/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:report[k] for k in ("status","source","functions","complete_parent_inverse")},sort_keys=True))
if __name__=="__main__":main()
