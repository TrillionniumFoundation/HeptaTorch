#!/usr/bin/env python3
"""Exact, isolated main3692 source recovery; never compile or run HIA/native/Torch."""
import argparse, hashlib, importlib.util, json, os, re, stat, sys, traceback
from pathlib import Path, PurePosixPath

CUSTODY={"bytes":2262819,"sha256":"f8d26a64057f73f8cd464a0a3a1f2600d595d67bf135152a242548fb4fe0a7fc"}
PROOF={"bytes":691935,"sha256":"4e1273fadb2758b5023cec62378ab0fa5caa5b75563dca0c1211787df14c8870"}
MAIN={"bytes":11877133,"sha256":"24e1539a478c9a4c5409392c2e0bd775bb5532cb352d20193488f7ff9d4d3de3"}
SAVED={"bytes":11610531,"sha256":"44ccd9f062f180a3e9a540f9e83b04396ddf0b554a5e88e555f1431676002b15"}
RANK={"bytes":2920,"sha256":"f2c94049d2191f7b0c1aef947ca0df77cc6473d328ee09420fd1197ca65771cf"}
COMMIT="34da88afacfc5680dc3274f8082edca87be4206a"
ROOTS=["backward_command","ranknmmad3128_input","ranknmmad3128_backward",
       "ranknf64suffix_preflight","ranknf64prefix_contains","gradient_assign","gradient_direct"]
CP="basis-core3692/basis-core3675/basis-core3670/"
CHECKERS={"calls":CP+"basis-call-checker.py","structure":CP+"basis-source-checker.py",
          "dense":CP+"basis-dense-builder.py","slots":CP+"basis-ssa-slot-checker.py"}
EXTERNALS=["cg_putw","rng_next","rng_next64","rng_restore","rng_seed","rng_unit32","rng_unit64","round_bf16","round_f16"]

def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):
    if isinstance(raw,str):raw=raw.encode("utf-8","strict")
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def pairs(items):
    value={}
    for k,v in items:
        need(k not in value,"duplicate JSON key: "+k);value[k]=v
    return value
def nonfinite(value):raise ValueError("nonfinite JSON token: "+value)
def parse(raw):return json.loads(raw.decode("utf-8","strict"),object_pairs_hook=pairs,parse_constant=nonfinite)
def encode(value):return (json.dumps(value,sort_keys=True,indent=2,ensure_ascii=True,allow_nan=False)+"\n").encode()
def read(path):
    path=Path(path);need(path.is_absolute(),"absolute path")
    for p in (path,*path.parents):need(not p.is_symlink(),"no symlink component: "+str(p))
    a=path.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,"ordinary single-link file: "+str(path))
    raw=path.read_bytes();b=path.lstat()
    need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in
        ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input")
    return raw
def fixed(path,want):
    raw=read(path);need(pin(raw)==want,"complete fixed input: "+str(path));return raw
def put(path,raw):
    need(not path.exists() and not path.is_symlink(),"fresh output: "+str(path))
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
    need(read(path)==raw,"complete output readback");return pin(raw)
def save(path,value):return put(path,encode(value))
def relative(name):
    need(isinstance(name,str) and name!="","nonempty path")
    p=PurePosixPath(name)
    need(not p.is_absolute() and str(p)==name and all(x not in (".","..","") for x in p.parts),"exact relative source path")
    return p
def module(path,name):
    sp=importlib.util.spec_from_file_location(name,path)
    need(sp is not None and sp.loader is not None,"original module loader")
    m=importlib.util.module_from_spec(sp);sys.modules[name]=m;sp.loader.exec_module(m);return m

def unpack(custody,package):
    plan=custody["complete_plan"];rows=plan["source_files"];values=custody["complete_unique_source_blobs"]
    need(custody["schema"]=="heptatorch.main3692.complete353-original-source-package-custody.v1" and
         custody["fixed_commit"]==plan["fixed_commit"]==COMMIT,"original main producer")
    need(len(rows)==353 and len({r["path"] for r in rows})==353 and len(values)==187 and
         set(values)=={r["blob"] for r in rows} and sum(r["bytes"] for r in rows)==3302325,"complete353/187 population")
    admitted={}
    for row in rows:
        name=str(relative(row["path"]));item=values[row["blob"]]
        need(set(item)=={"bytes","sha256","complete_source"},"complete source shape")
        raw=item["complete_source"].encode("utf-8","strict");wanted={k:row[k] for k in ("bytes","sha256")}
        need(pin(raw)==wanted=={k:item[k] for k in ("bytes","sha256")},"whole source: "+name)
        need(hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==row["blob"],"complete Git binding")
        put(package/name,raw);admitted[name]=wanted
    lock=parse(read(package/"source-lock.json"))
    need(set(lock)=={"schema","files"} and lock["schema"]=="heptatorch.combined-core3692.source-lock.v6" and
         {n:p for n,p in admitted.items() if n!="source-lock.json"}==lock["files"],"unchanged original whole353 lock")
    return admitted

def validate(package,raw,proof):
    mods={n:module(package/p,"fixed_main3692_"+n) for n,p in CHECKERS.items()}
    C,S,B,A=(mods[n] for n in ("calls","structure","dense","slots"))
    need(pin(raw)==MAIN,"entire exact main3692")
    dense=B.parse_source(raw);bodies=C.functions(raw.decode("ascii","strict"))
    need(dense["functions"]==len(bodies)==3692 and
         {n:b.decode("ascii") for n,b in dense["definitions"].items()}==bodies,"original strict parser complete EOF")
    need(pin(bodies["gradient_direct"])==RANK,"final original MSE rank guard")
    highest=0
    for n,b in bodies.items():
        S.check_function(n,b.encode());slot=A.highest_slot(b.encode())
        need(slot<=2047,"original SSA limit: "+n);highest=max(highest,slot)
    calls=C.check_calls(bodies,bodies)
    need(calls==proof["complete_call_ABI_and_DAG"] and sorted(calls)==EXTERNALS,"original external ABI and full DAG")
    for n,want in proof["all22_MSE_body_identities"].items():need(pin(bodies[n])==want,"all22 final MSE bodies")
    order=list(bodies)
    graph={n:list(dict.fromkeys(re.findall(r'\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}',b))) for n,b in bodies.items()}
    seen=set();external=set();todo=list(ROOTS)
    while todo:
        n=todo.pop()
        if n in seen:continue
        if n not in bodies:external.add(n);continue
        seen.add(n);todo.extend(graph[n])
    return {"functions":3692,"highest_SSA_slot":highest,"complete_call_ABI_and_DAG":calls,"roots":ROOTS,
      "complete_entry_closure":{n:{"identity":pin(bodies[n]),"callees":graph[n],"complete_body":bodies[n]} for n in order if n in seen},
      "closure_external":sorted(external),"complete_function_metadata":{n:{"identity":pin(bodies[n]),"callees":graph[n]} for n in order},
      "complete_original_order":order,"final_MSE_rank_guard":RANK}

def run(a):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "invoke Python -I -S -B")
    paths=[Path(os.path.abspath(x)) for x in (a.package_custody,a.original_proof,a.saved3595 or a.main3692)]
    output=Path(os.path.abspath(a.output))
    for p in (output.parent,*output.parent.parents):need(not p.is_symlink(),"no output symlink ancestor")
    need(output.parent.is_dir() and not output.exists() and not output.is_symlink(),"fresh output directory")
    need(all(output!=p and output not in p.parents for p in paths),"output disjoint from fixed inputs")
    package_raw=fixed(paths[0],CUSTODY);proof_raw=fixed(paths[1],PROOF)
    original=fixed(paths[2],SAVED if a.saved3595 else MAIN);custody=parse(package_raw);proof=parse(proof_raw)
    need(proof["source"]==MAIN and proof["parent"]==SAVED and proof["functions"]==3692 and
         proof["status"]=="PASS_COMPLETE_CORE3692_DIRECT_RANK_SOURCE_ONLY","complete original actual source proof")
    output.mkdir()
    state={"schema":"heptatorch.main3692.portable-source-recovery.v1","status":"STARTED",
      "mode":"original353_composer" if a.saved3595 else "direct_exact_source",
      "source_input":pin(original),"native_executed":False,"Torch_executed":False,"HIA_VM_executed":False,
      "qualification_transferred":False}
    try:
        package=output/"original-source-package";package.mkdir();admitted=unpack(custody,package)
        need(admitted==proof["source_inputs"],"complete353 exact actual proof pins")
        save(output/"complete-input-admission.json",{"fixed_commit":COMMIT,"source_inputs":admitted,"source_input":pin(original)})
        if a.saved3595:
            top=module(package/"compose.py","fixed_main3692_original_top")
            raw,result=top.compose(paths[2],output/"original-replay")
            need(pin(raw)==MAIN and result==proof,"complete original source and proof reproduced")
            save(output/"complete-generated-source-admission.json",result)
            state["complete_original_Python_composer_executed"]=True
        else:
            raw=original;state["complete_original_Python_composer_executed"]=False
        validation=validate(package,raw,proof)
        save(output/"complete-source-validation.json",validation)
        put(output/"aggregate.hepta",raw)
        parts=[]
        for i,at in enumerate(range(0,len(raw),3000000)):
            body=raw[at:at+3000000];name="aggregate.part-"+str(i)+".hepta"
            parts.append({"ordinal":i,"offset":at,"path":name,**put(output/name,body)})
        need(len(parts)==4 and b"".join(read(output/r["path"]) for r in parts)==raw,"full four-part reassembly")
        save(output/"source-index.json",{"schema":"heptatorch.main3692.recovered-source-index.v1",
             "source":MAIN,"functions":3692,"parts":parts,"concatenation":"ordinal order without separators"})
        for n,want in admitted.items():fixed(package/n,want)
        need(read(paths[0])==package_raw and read(paths[1])==proof_raw and read(paths[2])==original,"all original inputs unchanged")
        state.update(status="PASS_COMPLETE_EXACT_MAIN3692_SOURCE_RECOVERY",source=MAIN,functions=3692,
          complete_original_source_inputs=353,complete_original_actual_proof=PROOF,parts=parts,
          validation=pin(read(output/"complete-source-validation.json")),qualification="HOLD_SOURCE_ONLY")
        save(output/"recovery-report.json",state)
        print(json.dumps({k:state[k] for k in ("status","source","functions","qualification")}),flush=True)
    except BaseException as e:
        state.update(status="FAIL_SOURCE_RECOVERY",error_type=type(e).__name__,error=str(e),complete_traceback=traceback.format_exc())
        save(output/"recovery-failure.json",state);raise

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--package-custody",required=True);p.add_argument("--original-proof",required=True)
    g=p.add_mutually_exclusive_group(required=True);g.add_argument("--saved3595");g.add_argument("--main3692")
    p.add_argument("--output",required=True);run(p.parse_args())
if __name__=="__main__":main()
