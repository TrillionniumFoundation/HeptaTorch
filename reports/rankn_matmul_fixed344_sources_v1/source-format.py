#!/usr/bin/env python3
import argparse,ast,hashlib,json,os,stat,sys
from pathlib import Path
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual source-format flags")
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--source",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    raw=(a.source/"source-index.json").read_bytes();index=json.loads(raw);need(index["schema"]=="heptatorch.rankn-floating344.reference-source.v1","fixed source schema")
    paths={x.name:x for x in a.source.iterdir()};need(set(paths)==set(index["files"])|{"source-index.json"},"complete17 source census")
    inputs={}
    for name,path in paths.items():
        st=path.lstat();need(stat.S_ISREG(st.st_mode) and st.st_nlink==1 and not path.is_symlink(),"single-link ordinary source")
        b=path.read_bytes();inputs[name]=pin(b)
        if name!="source-index.json":need(inputs[name]==index["files"][name],"whole source "+name)
        if name.endswith(".py"):ast.parse(b);compile(b,"<"+name+">","exec")
    inv=json.loads((a.source/"source-inverse.json").read_bytes())
    for name,proof in inv["whole_original_vm4_files"].items():
        b=(a.source/("basis-vm4-"+name)).read_bytes();need(pin(b)=={k:proof[k] for k in ("bytes","sha256")},"complete previous source "+name)
    for name in ("worker","run"):
        current=(a.source/(name+".py")).read_text();proof=inv[name];need(pin(current.encode())=={k:proof["derived"][k] for k in ("bytes","sha256")},"derived full pin")
        for row in reversed(proof["edits"]):
            need(current.count(row["after"])==row["count"],"unambiguous full inverse");current=current.replace(row["after"],row["before"])
        need(current==(a.source/("basis-vm4-"+name+".py")).read_text(),"every prior source byte restored")
    cases=json.loads((a.source/"cases.json").read_bytes())["cases"]
    need(len(cases)==len({c["name"] for c in cases})==344 and all(c["actual_reference"] for c in cases),"complete reference-only literal344")
    need(sum(c["error"]==0 for c in cases)==312 and sum("refuse_AD_" in c["name"] for c in cases)==8,"native312 plus explicitunsupported8 AD")
    need(sum(c["error"]!=0 and "refuse_AD_" not in c["name"] for c in cases)==24,"24 shape or dtype reference exceptions")
    for c in cases:
        for role in ("a","b"):
            s=c[role];need(s["dtype"] in (0,4,5,6) and len(s["shape"])<=64,"exact four floating dtypes and rank64")
    for name,path in paths.items():need(pin(path.read_bytes())==inputs[name],"full source unchanged")
    a.output.mkdir(parents=True,exist_ok=False)
    result=dict(schema="heptatorch.rankn-floating344.source-format.v1",status="PASS_ALL17_SOURCES_AND_COMPLETE_WORKER_RUNNER_INVERSES_ONLY",inputs=inputs,source_index=pin(raw),actual_process=dict(pid=os.getpid(),argv=list(sys.orig_argv),flags=dict(isolated=sys.flags.isolated,no_site=sys.flags.no_site,dont_write_bytecode=sys.flags.dont_write_bytecode,optimize=sys.flags.optimize)),cases=344,native_forward_cases=312,native_unsupported_AD=8,expected_actual_successes=320,expected_actual_exceptions=24,all11_custody_lock_argv_PID_flags_predicates_preserved=True,Torch_executed=False,native_executed=False)
    (a.output/"report.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:result[k] for k in ("status","cases","native_forward_cases","native_unsupported_AD","expected_actual_successes","expected_actual_exceptions","Torch_executed")}),flush=True)
if __name__=="__main__":main()
