#!/usr/bin/env python3
"""Bind complete final113 source and preserve a cut-free numeric HIA closure."""
import argparse, hashlib, json, os, resource, signal, stat, sys, time, traceback, types
from pathlib import Path

PIN_PROFILE = (49864, "3871b4cd0a56a82adc0a3cb28b6b18b34f9f1b5a6ad27976c026cd1efa09d46d")
PIN_PLAN = (18271, "b70166982f0b87255fa0ead771f8e867302e13fe77ab1d3c9c51efc545e1df19")
PIN_ORACLE = (10200, "acea83a1081553f85a0f71d0b29a73ded6a81ef83575ea5a2d483aeabcb457b1")
PIN_VM = (7092, "35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c")
ROOTS = [
    "r43_sgd_mul_value_v2", "r43_sgd_axpy_value_v2", "r43_sgd_gradient_value_v2",
    "r56_sgd_nan_tail_value_v1", "tsgd229_value", "half_mul_to_f32", "half_mul_cast",
    "tsgd_ieee_readable_word", "tosgd_checked_alpha", "tb220_finite_word",
]
def need(v, message):
    if not v: raise AssertionError(message)
def identity(raw):
    return {"bytes":len(raw), "sha256":hashlib.sha256(raw).hexdigest(),
            "git_blob_sha":hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()}
def physical(st):
    return {k:getattr(st,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
def read(path, expected=None):
    need(not path.is_symlink(), "no symlink input "+str(path))
    with path.open("rb") as f:
        a=physical(os.fstat(f.fileno())); need(stat.S_ISREG(a["st_mode"]), "regular file")
        raw=f.read(); b=physical(os.fstat(f.fileno()))
    need(a==b and len(raw)==a["st_size"], "complete stable input "+str(path))
    p=identity(raw)
    if expected:
        n,h=(expected["bytes"],expected["sha256"]) if isinstance(expected,dict) else expected
        need(p["bytes"]==n and p["sha256"]==h, "whole input pin "+str(path))
    return raw,dict(path=str(path),content=p,physical_before=a,physical_after=b)
def write(path, raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
    back, ph=read(path);need(back==raw,"complete output readback")
    return ph
def encode(x):return (json.dumps(x,ensure_ascii=True,sort_keys=True,indent=2)+"\n").encode()
def module(name,raw,path):
    m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),"exec"),m.__dict__);return m
def main():
    a=argparse.ArgumentParser();a.add_argument("--package",required=True);a.add_argument("--controls",required=True)
    a.add_argument("--vm",required=True);a.add_argument("--output",required=True);o=a.parse_args()
    out=Path(o.output);out.mkdir(parents=True,exist_ok=False)
    resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
    os.nice(19-os.nice(0))
    def alarm(*_):raise TimeoutError("original 15 second source preparation boundary")
    signal.signal(signal.SIGALRM,alarm);signal.alarm(15)
    start=time.monotonic();cpu=time.process_time()
    report={"status":"FAIL","schema":"heptatorch.final96.numeric-closure-preparation.v1",
            "native_executed":False,"Torch_executed":False,"Owner_or_runtime_qualification":False}
    try:
        root=Path(o.package).resolve(strict=True);ctrl=Path(o.controls).resolve(strict=True)
        pr,pp=read(root/"PROFILE.json",PIN_PROFILE);P=json.loads(pr)
        planraw,planph=read(ctrl/"PREDECLARED_PLAN.v2.json",PIN_PLAN);plan=json.loads(planraw)
        oracle_raw,oph=read(ctrl/"INTEGER_IEEE_EXPECTED.v1.py",PIN_ORACLE)
        vmraw,vph=read(Path(o.vm),PIN_VM)
        O=module("integer_expected",oracle_raw,ctrl/"INTEGER_IEEE_EXPECTED.v1.py")
        oracle_checks=O.selfcheck()
        V=module("original_hia_vm",vmraw,Path(o.vm))
        expected=dict(P["files"]);expected["PROFILE.json"]={"bytes":PIN_PROFILE[0],"sha256":PIN_PROFILE[1]}
        expected[P["builder"]["path"]]=P["builder"];expected[P["stack_inspector"]["path"]]=P["stack_inspector"]
        need(len(expected)==113,"complete113 population")
        actual={str(p.relative_to(root)) for p in root.rglob("*") if p.is_file()}
        need(actual==set(expected),"complete113 path population")
        census=[]
        for path,p in sorted(expected.items()):
            raw,ph=read(root/path,p);census.append(dict(relative_path=path,**ph))
        builder_raw,bph=read(root/P["builder"]["path"],P["builder"])
        B=module("original_complete_builder",builder_raw,root/P["builder"]["path"])
        need(B.LIMITS==P["original14_limits"] and len(B.LIMITS)==14,"all14 unchanged")
        manifest_raw,mph=read(root/P["source_manifest"],P["files"][P["source_manifest"]])
        M=json.loads(manifest_raw);source_root=(root/P["source_manifest"]).parent
        bound=[]
        def bind(path, sha=None):
            raw,ph=read(path)
            need(sha is None or ph["content"]["sha256"]==sha,"original builder binding")
            bound.append(ph);return raw
        runtime,units,summary=B.check_sources(M,source_root,bind)
        need(identity(runtime)["sha256"]==plan["source"]["sha256"] and len(runtime)==plan["source"]["bytes"],"actual af72 whole runtime")
        need((summary["functions"],summary["blocks"],summary["instructions"],len(units))==(4524,44594,210300,64),"whole counts")
        modules={};providers={};all_named={};unit_rows=[]
        for entry,raw,unit in units:
            uname=entry["name"];modules[uname]=unit
            unit_rows.append(dict(name=uname,whole=identity(raw),definitions=len(unit["definitions"]),exports=unit["exports"],imports=sorted(unit["imports"])))
            for n,body in unit["definitions"].items():
                all_named.setdefault(n,[]).append({"unit":uname,"body":identity(body)})
            for n in unit["exports"]:
                need(n not in providers,"unique exported provider "+n);providers[n]=uname
        def resolve(uname,n):
            unit=modules[uname]
            if n in unit["definitions"]:return uname,n
            need(n in unit["imports"] and n in providers,"module-scoped original import "+uname+"/"+n)
            return providers[n],n
        reached=set();todo=[(providers[n],n) for n in ROOTS]
        while todo:
            uname,n=todo.pop()
            if (uname,n) in reached:continue
            reached.add((uname,n))
            todo.extend(resolve(uname,c) for c in sorted(modules[uname]["calls"][n]))
        definitions={};owners={};calls={}
        for uname,n in sorted(reached):
            need(n not in definitions,"numeric closure cannot flatten ambiguous local name "+n)
            definitions[n]=modules[uname]["definitions"][n];owners[n]=uname;calls[n]=modules[uname]["calls"][n]
        closure=set(definitions)
        need("round_f16" in definitions and owners["round_f16"]=="rng03","original Half provider, no host cut")
        functions={}
        opcodes={};total_blocks=0;total_instructions=0
        for n in sorted(closure):
            body=definitions[n].decode("ascii");parsed=V.parse(body)
            need(parsed["name"]==n,"original parse name")
            need(all(t=="u64" for _,t in parsed["params"]) and parsed["returns"]==["u64"],"pure scalar ABI "+n)
            need(all(x in closure for x in calls[n]),"complete static call closure")
            for block in parsed["blocks"].values():
                total_blocks+=1
                for inst in block["code"]:
                    total_instructions+=1
                    if inst[0]=="op":
                        opcodes[inst[2]]=opcodes.get(inst[2],0)+1
                        need(not inst[2].startswith("buffer."),"pure arithmetic closure must not hide buffer access")
            functions[n]={"source":body,"content":identity(definitions[n]),"unit":owners[n],"callees":sorted(calls[n])}
        result={"schema":"heptatorch.final96.complete-pure-numeric-hia-closure.v1","whole_source":identity(runtime),
                "profile":identity(pr),"original_VM":identity(vmraw),"original14":B.LIMITS,
                "roots":ROOTS,"functions":functions,"all64_source_summary":summary,"all64_units":unit_rows,
                "static_all_branch_closure":True,"host_numeric_substitution":False}
        outputs={}
        for name,raw in (("COMPLETE_HIA_CLOSURE.json",encode(result)),("ALL113_BINDINGS.json",encode(census)),
                         ("ORIGINAL_SOURCE_VM.py",vmraw),("PREDECLARED_PLAN.v2.json",planraw),
                         ("INTEGER_IEEE_EXPECTED.v1.py",oracle_raw),("ORACLE_KNOWN_IDENTITIES.json",encode(oracle_checks))):
            outputs[name]=write(out/name,raw)
        # Re-read the complete package, not just metadata after producing the closure.
        after=[]
        for row in census:
            raw,ph=read(root/row["relative_path"],row["content"])
            need(ph["physical_before"]==row["physical_after"],"package physical identity unchanged")
            after.append(dict(relative_path=row["relative_path"],**ph))
        outputs["ALL113_AFTER_BINDINGS.json"]=write(out/"ALL113_AFTER_BINDINGS.json",encode(after))
        report.update(status="PASS_COMPLETE113_NUMERIC_SOURCE_CLOSURE_ONLY",package=str(root),source=identity(runtime),
            profile=pp,plan=planph,oracle=oph,original_vm=vph,original_builder=bph,source_manifest=mph,
            original14=B.LIMITS,summary=summary,complete_linked_definition_population=sum(len(x["definitions"]) for x in modules.values()),
            duplicate_local_names={n:rows for n,rows in all_named.items() if len(rows)>1},
            closure_functions=len(functions),closure_blocks=total_blocks,closure_instructions=total_instructions,
            opcodes=opcodes,original_half_provider_unit=owners["round_f16"],known_oracle_checks=len(oracle_checks),
            outputs=outputs)
    except BaseException as e:
        report.update(exception_type=type(e).__name__,exception=str(e),traceback=traceback.format_exc())
    report.update(elapsed_seconds=time.monotonic()-start,cpu_seconds=time.process_time()-cpu,
                  observed_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),
                  observed_AS=list(resource.getrlimit(resource.RLIMIT_AS)),nice=os.nice(0),
                  maxrss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,python=sys.version)
    write(out/"REPORT.json",encode(report))
    signal.alarm(0)
    print(json.dumps({"status":report["status"],"report":identity(encode(report)),"output":str(out)},sort_keys=True),flush=True)
    return 0 if report["status"].startswith("PASS_") else 1
if __name__=="__main__":sys.exit(main())
