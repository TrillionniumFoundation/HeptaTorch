#!/usr/bin/env python3
"""Lossless readback of the already completed two cold builds; executes no toolchain or native."""
import argparse,hashlib,json,os,stat,sys
from pathlib import Path
def need(v,m):
    if not v: raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
    try:
        a=os.fstat(fd);need(stat.S_ISREG(a.st_mode),"ordinary file")
        with os.fdopen(os.dup(fd),"rb") as f:b=f.read()
        z=os.fstat(fd)
        need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns,a.st_mode)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns,z.st_mode) and len(b)==a.st_size,"stable entire file "+str(p))
        return b,stat.S_IMODE(a.st_mode)
    finally:os.close(fd)
def dump(p,v):
    raw=(json.dumps(v,ensure_ascii=False,sort_keys=True,indent=2)+"\n").encode()
    with p.open("xb") as f:f.write(raw)
    need(read(p)[0]==raw,"output exact readback");return pin(raw)
def main():
    a=argparse.ArgumentParser();a.add_argument("--config",required=True,type=Path);a.add_argument("--sha256",required=True);q=a.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated")
    cb,_=read(q.config);need(pin(cb)["sha256"]==q.sha256,"complete config");C=json.loads(cb);R=Path(C["root"]);O=Path(C["output"]);O.mkdir(parents=True,exist_ok=False)
    files={}
    for n,w in C["metadata"].items():
        p=Path(n);need(not p.is_absolute() and ".." not in p.parts,"relative ordinary name")
        b,m=read(R/p);need(pin(b)==w,"whole metadata "+n);files[n]=dict(text=b.decode("utf-8"),pin=w,mode=m)
    report=json.loads(files["report.json"]["text"])
    need(report["status"]=="PASS_COMPLETE_PAIRED_COLD_BUILD" and report["source"]==C["source"] and report["native"]==C["native"],"complete actual cold identities")
    need(report["functions"]==3400 and report["partition_units"]==30 and report["product_count"]==97,"actual population")
    need(all(report[k] for k in ("complete_products_identical","complete_products_and_reports_reread_after_both_builds","all_inputs_unchanged","whole_original_native_block_inverse","all_original_semantic_predicates_preserved")),"all original predicates")
    need(not any(report[k] for k in ("native_application_executed","Torch_executed","numerical_qualification_transferred","default_runtime_promoted","full_pytorch_rewrite_complete")),"scope")
    products={}
    for which in ("native-first","native-second"):
        root=R/which;inv=json.loads(files[which+"-products.json"]["text"])
        need(len(inv)==97 and pin(files[which+"/build.json"]["text"].encode())==report["builds"][which]["build"],"complete build and product population")
        need({str(p.relative_to(root)) for p in root.rglob("*") if p.is_file() and p.name!="build.json"}==set(inv),"complete product census")
        actual={}
        for n,w in inv.items():
            rel=Path(n);need(not rel.is_absolute() and ".." not in rel.parts,"relative product")
            b,m=read(root/rel);got=dict(**pin(b),mode=m);need(got==w,"entire product and mode "+which+"/"+n)
            if which=="native-second":need(b==read(R/"native-first"/rel)[0],"whole product byte equality "+n)
            actual[n]=got
        need(actual["heptatorch"]==dict(**C["native"],mode=C["native_mode"]),"actual executable and mode")
        products[which]=actual
    need(products["native-first"]==products["native-second"],"both complete97 products")
    bindings={}
    for p,w in report["inputs"].items():
        b,m=read(p);need(pin(b)==w,"original whole input "+p);bindings[p]=dict(pin=w,mode=m)
    for row in report["processes"]:
        t=row["terminal"];phase=row["phase"]
        need(t["exit_code"]==0 and t["started"] and t["stdout_EOF"] and t["stderr_EOF"] and not t["forced_cleanup"] and not t["cleanup_errors"] and not t["running_descendants_after_cleanup"],"original complete process "+phase)
        for stream in ("stdout","stderr"):
            b=files["processes/"+phase+"/runner."+stream]["text"].encode()
            need(len(b)==t[stream+"_bytes"] and pin(b)["sha256"]==t[stream+"_sha256"],"complete stream "+phase+"/"+stream)
    for n,w in C["metadata"].items():need(pin(read(R/n)[0])==w,"metadata reread "+n)
    for p,v in bindings.items():
        b,m=read(p);need(pin(b)==v["pin"] and m==v["mode"],"whole input reread "+p)
    packet=dict(schema="heptatorch.singlemul3400.complete-cold-metadata.r157.v1",files=files)
    pp=dump(O/"metadata.json",packet)
    result=dict(schema="heptatorch.singlemul3400.cold-lossless-readback.r157.v1",status="PASS_COMPLETE_TWO_BUILDS_AND_ALL_METADATA",source=C["source"],native=C["native"],functions=3400,partition_units=30,products_per_build=97,physical_products_read=194,all_product_bytes_and_modes_equal=True,metadata_files=len(files),metadata=pp,full_inputs=len(bindings),input_bindings=bindings,all_input_rereads_equal=True,original_process_count=len(report["processes"]),whole_original_two_build_report=C["metadata"]["report.json"],compiler_executed_here=False,linker_executed_here=False,native_executed_here=False,Torch_executed_here=False,numerical_qualification_transferred=False)
    rp=dump(O/"report.json",result);print(json.dumps(dict(status=result["status"],report=rp,metadata=pp,files=len(files),products=194)),flush=True)
if __name__=="__main__":main()
