#!/usr/bin/env python3
"""Construct a new complete 113-file high-rank low-precision Adam source candidate."""
import argparse, hashlib, json, os, re, resource, signal, stat, sys, time, traceback, types, zlib
from pathlib import Path
sys.dont_write_bytecode = True
PARENT_PROFILE = {"bytes":22891,"sha256":"2c1c2fc38ccb68ad9c71a9e10d2935181465a3c31e5195dc361141a3663ee89c"}
PARENT_ENTRY = {"bytes":11421,"sha256":"1529d714f3e7d2a6321411335b207d38c9d319b3e88707c9d0f6fc73c0300fd6"}
PARENT_RUNTIME = {"bytes":15993805,"sha256":"0b78d42fd8ff0ae4a27224c5828bc89a51464258f36148a2dd116f363c63d937"}
DELTA = {"bytes":861581,"sha256":"2259cdcda423d666db50f4ecf1003de005146d95326fbddbefa1c291057be3ca"}
PARTITION = {"bytes":6957,"sha256":"6d0a791f15ec41be2af98b5a99b3aba0c7e6b2a697f3617683d8b4d0d9b5057d"}
NAME = "current4626-adam-lowp-rankn-source-v1"
RUNTIME = "source82/tools/current_runtime/source/runtime.hepta"
UNIT_PREFIX = "source82/tools/current_runtime/source/units/"
MANIFEST = "source82/tools/current_runtime/source/manifest.json"
MAX_CPU, MAX_WALL, MAX_AS = 60, 90, 2147483648

def need(v,m):
    if not v: raise ValueError(m)
def pin(b):
    return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def dump(v):
    return (json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def same(b,p,m):
    need(pin(b)==p,m)
def safe_read(path,expected=None):
    path=Path(path)
    need(not path.is_symlink() and all(not x.is_symlink() for x in path.parents),"no symlink input")
    with path.open("rb") as f:
        before=os.fstat(f.fileno());need(stat.S_ISREG(before.st_mode),"regular input")
        raw=f.read();need(f.read()==b"","input EOF")
        after=os.fstat(f.fileno())
    fields=lambda q:(q.st_dev,q.st_ino,q.st_size,q.st_mtime_ns,q.st_ctime_ns)
    need(fields(before)==fields(after)==fields(path.lstat()),"input physical identity unchanged")
    if expected is not None:same(raw,expected,str(path))
    return raw
def write(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as f:f.write(raw);f.flush()
    need(safe_read(path)==raw,"complete output readback "+str(path))
def module(raw,name,path):
    m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),"exec"),m.__dict__);return m
def cap():
    resource.setrlimit(resource.RLIMIT_CPU,(MAX_CPU,MAX_CPU))
    resource.setrlimit(resource.RLIMIT_AS,(MAX_AS,MAX_AS))
    signal.signal(signal.SIGALRM,lambda *_:(_ for _ in ()).throw(TimeoutError("original 90-second source deadline")))
    signal.alarm(MAX_WALL)

def construct(args,report):
    start=time.monotonic();cpu=time.process_time()
    parent=Path(args.package).resolve(strict=True); entry=Path(args.entry).resolve(strict=True)
    frozen=Path(args.frozen).resolve(strict=True);out=Path(args.output).absolute()
    need(not out.exists() and parent not in out.parents and out not in parent.parents,"fresh independent output")
    out.mkdir(parents=True);report["output"]=str(out)
    rawentry=safe_read(entry,PARENT_ENTRY)
    E=module(rawentry,"fixed_parent_entry",entry)
    need(E.EXPECTED_PROFILE==PARENT_PROFILE,"complete parent entry binding")
    ctx=E.load(parent);olddata=ctx["data"];B=ctx["builder"]
    same(olddata["PROFILE.json"],PARENT_PROFILE,"parent profile")
    same(olddata[RUNTIME],PARENT_RUNTIME,"complete parent runtime")
    parent_check=E.check(ctx);write(out/"PARENT_SOURCE_REPORT.json",dump(parent_check))
    rawdelta=safe_read(frozen/"DELTA.json",DELTA);rawplan=safe_read(frozen/"PARTITION_PLAN.json",PARTITION)
    delta=E.parse(rawdelta);plan=E.parse(rawplan)
    need(delta["base"]["runtime_sha256"]=="658cce52d5dee5ef3709235e899686233415893f0343bfa89105b3f582a76f6d","original development context")
    runtime_old=B.parse_source(olddata[RUNTIME]); olddefs=runtime_old["definitions"]
    need(len(olddefs)==4588,"fixed whole parent population")
    added={n:b.encode() for n,b in delta["additions"].items()}
    changed={n:b.encode() for n,b in delta["changed"].items()}
    need(len(added)==38 and len(changed)==26 and not(set(added)&set(olddefs)),"exact new and changed population")
    need(set(changed)<=set(olddefs),"all changed originals exist")
    for row in delta["relations"]:
        before=row["before"].encode();after=row["after"].encode()
        need(olddefs[row["source"]]==before,"complete original body "+row["source"])
        v=before
        for edit in row["edits"]:
            a,b=edit["before"].encode(),edit["after"].encode();need(v.count(a)==1,"forward occurrence");v=v.replace(a,b)
        need(v==after and after==(added|changed)[row["target"]],"whole forward")
        for edit in reversed(row["edits"]):
            a,b=edit["before"].encode(),edit["after"].encode();need(v.count(b)==1,"inverse occurrence");v=v.replace(b,a)
        need(v==before,"complete inverse")
    runtime=olddata[RUNTIME]
    for n,after in changed.items():
        before=olddefs[n];need(runtime.count(before)==1,"one full runtime original");runtime=runtime.replace(before,after)
    addition_order=list(added)
    appended=b"".join(added[n] for n in addition_order)
    runtime+=appended
    inverse=runtime[:-len(appended)]
    for n in reversed(list(changed)):need(inverse.count(changed[n])==1,"one reverse runtime body");inverse=inverse.replace(changed[n],olddefs[n])
    need(inverse==olddata[RUNTIME],"whole aggregate runtime inverse")
    parsed_runtime=B.parse_source(runtime);newdefs=parsed_runtime["definitions"]
    need(set(newdefs)==set(olddefs)|set(added),"exact aggregate set")
    for n in olddefs:need(newdefs[n]==changed.get(n,olddefs[n]),"complete old function retention "+n)
    for n in olddefs:
        need(B.signature(B.HEADER.match(olddefs[n]))==B.signature(B.HEADER.match(newdefs[n])),"all original ABI headers")
    manifest=E.parse(olddata[MANIFEST])
    units={r["path"].split("/")[-1]:B.parse_source(olddata[UNIT_PREFIX+r["path"].split("/")[-1]],unit=True) for r in manifest["units"]}
    raw_units={r["path"].split("/")[-1]:olddata[UNIT_PREFIX+r["path"].split("/")[-1]] for r in manifest["units"]}
    placements=plan["new_function_placement"];moves=plan["unchanged_old_bodies_relocated"]
    need(set(placements)==set(added) and len(moves)==30,"complete partition plan")
    order={u:list(v["definitions"]) for u,v in units.items()}
    for n,row in moves.items():
        need(row=={"from":"scan3920v1_26.hepta","to":"f64_normalization_math_r46_v1.hepta"},"fixed unchanged-body move")
        need(units[row["from"]]["definitions"][n]==olddefs[n] and n not in changed,"no arithmetic body change")
        order[row["from"]].remove(n);order[row["to"]].append(n)
    for n,u in placements.items():need(u in units,"same existing 64 units");order[u].append(n)
    support_names={"rng03.hepta","owners.hepta"}
    exported_order={u:(units[u]["exports"] if u in support_names else ns) for u,ns in order.items()}
    providers={n:u for u,ns in exported_order.items() for n in ns}
    need(len(providers)==sum(map(len,exported_order.values())),"unique complete exported provider set")
    allbodies=dict(newdefs)
    for u in support_names:
        for n in units[u]["exports"]:
            need(n not in allbodies,"support export distinct from core")
            allbodies[n]=units[u]["definitions"][n]
    new_units={};unit_relations=[];census=[]
    for u,parsed in units.items():
        if u in support_names:
            new_units[u]=raw_units[u]
            census.append({"unit":u,"source":pin(raw_units[u]),"definitions":len(parsed["definitions"]),"declarations":len(parsed["signatures"]),"blocks":parsed["blocks"],"instructions":parsed["instructions"]})
            continue
        ns=order[u];local=set(ns)
        import_order=[n for n in parsed["imports"] if n not in local]
        required=set().union(*(set(x.decode() for x in B.CALL.findall(allbodies[n])) for n in ns))-local
        for n in sorted(required):
            if n not in import_order:import_order.append(n)
        need(all(n in providers and providers[n]!=u for n in import_order),"complete external providers")
        touched=ns!=list(parsed["definitions"]) or any(n in changed for n in ns) or import_order!=list(parsed["imports"])
        if touched:
            raw=raw_units[u].split(b"\n",1)[0]+b"\nexports("+",".join(ns).encode()+b")\n"
            for n in import_order:
                h=allbodies[n].split(b"\n",1)[0]
                raw+=re.sub(rb"entry\([A-Za-z_][A-Za-z_0-9]*\)$",b"external()",h)+b"\n"
            raw+=b"".join(allbodies[n] for n in ns)
        else:raw=raw_units[u]
        new_units[u]=raw
        q=B.parse_source(raw,unit=True)
        census.append({"unit":u,"source":pin(raw),"definitions":len(q["definitions"]),"declarations":len(q["signatures"]),"blocks":q["blocks"],"instructions":q["instructions"]})
        if raw!=raw_units[u]:
            unit_relations.append({"unit":u,"before":raw_units[u].decode(),"after":raw.decode(),"before_pin":pin(raw_units[u]),"after_pin":pin(raw)})
    data=dict(olddata);data[RUNTIME]=runtime
    for u,raw in new_units.items():data[UNIT_PREFIX+u]=raw
    manifest["name"]=NAME;manifest.pop("expected_native_sha256",None)
    manifest["runtime"]={"path":"runtime.hepta","sha256":pin(runtime)["sha256"],**{k:parsed_runtime[k] for k in ("functions","blocks","instructions")}}
    for row in manifest["units"]:
        row["sha256"]=pin(new_units[row["path"].split("/")[-1]])["sha256"];row.pop("expected_object_sha256",None)
    data[MANIFEST]=dump(manifest)
    profile=E.parse(olddata["PROFILE.json"]);profile["name"]=NAME
    profile["expected_native_sha256"]=None
    profile["source_counts"]={**{k:parsed_runtime[k] for k in ("functions","blocks","instructions")},"units_planned":64}
    for name in profile["files"]:profile["files"][name]=pin(data[name])
    profile["source_derivation"]={"schema":"heptatorch.adam-lowp-rankn.complete113.prepared.v1","parent_profile":PARENT_PROFILE,"parent_runtime":PARENT_RUNTIME,"parent_entry":PARENT_ENTRY,"exact_delta":DELTA,"partition_plan":PARTITION,"changed_functions":sorted(changed),"new_functions":addition_order,"unchanged_old_bodies_relocated":moves,"all_original_4588_ABI_headers_retained":True,"all_original_arithmetic_bodies_unchanged":True,"original14_limits_unchanged":True,"native_execution":False,"full_SOURCE_admission":False,"whole_Owner_qualification":False,"numerical_qualified":False}
    data["PROFILE.json"]=dump(profile)
    expected=pin(data["PROFILE.json"])
    newentry=re.sub(rb"^EXPECTED_PROFILE = .*\n",b"EXPECTED_PROFILE = "+json.dumps(expected,separators=(",",":")).encode()+b"\n",rawentry,count=1,flags=re.M)
    def neutral(b):return re.sub(rb"^EXPECTED_PROFILE = .*\n",b"EXPECTED_PROFILE = PIN\n",b,count=1,flags=re.M)
    need(neutral(newentry)==neutral(rawentry),"only exact profile binding in whole original entry")
    candidate=out/"package"
    for name,raw in data.items():write(candidate/name,raw)
    write(out/"ENTRY.py",newentry)
    NE=module(newentry,"new_fixed_entry",out/"ENTRY.py");nc=NE.load(candidate);new_check=NE.check(nc)
    E.recheck(ctx);NE.recheck(nc)
    need(profile["original14_limits"]==ctx["profile"]["original14_limits"]==B.LIMITS,"all original14 unchanged")
    proof={"schema":"heptatorch.adam-lowp-rankn.complete-source-relation.v1","runtime_before":pin(olddata[RUNTIME]),"runtime_after":pin(runtime),"whole_runtime_inverse_equal":True,"parent_alpha_preserved_unchanged":pin(olddefs["adagrad_public_state_bind_v1"]),"all_old_unchanged_functions":len(olddefs)-len(changed),"all_old_ABI_headers_unchanged":len(olddefs),"body_relations":delta["relations"],"new_bodies":delta["additions"],"units_before_after":unit_relations,"partition_plan":plan,"PROFILE_before":olddata["PROFILE.json"].decode(),"PROFILE_after":data["PROFILE.json"].decode(),"ENTRY_before":rawentry.decode(),"ENTRY_after":newentry.decode(),"MANIFEST_before":olddata[MANIFEST].decode(),"MANIFEST_after":data[MANIFEST].decode(),"complete64_census":census,"all113_before":[{"path":n,**pin(b)} for n,b in sorted(olddata.items())],"all113_after":[{"path":n,**pin(b)} for n,b in sorted(data.items())],"new_SOURCE":new_check}
    proof_raw=dump(proof);proof_z=zlib.compress(proof_raw,6);write(out/"COMPLETE_SOURCE_RELATION.json.zlib",proof_z)
    need(zlib.decompress(safe_read(out/"COMPLETE_SOURCE_RELATION.json.zlib"))==proof_raw,"full relation inverse")
    write(out/"SOURCE_REPORT.json",dump(new_check));write(out/"ALL64_CENSUS.json",dump(census))
    elapsed=time.monotonic()-start;elapsed_cpu=time.process_time()-cpu
    need(elapsed<=MAX_WALL and elapsed_cpu<=MAX_CPU,"actual source resource envelope")
    report.update(status="PASS_COMPLETE113_SOURCE_ONLY",parent_runtime=PARENT_RUNTIME,runtime=pin(runtime),profile=expected,entry=pin(newentry),functions=parsed_runtime["functions"],blocks=parsed_runtime["blocks"],instructions=parsed_runtime["instructions"],units=64,complete113_files=len(data),changed_original_functions=len(changed),new_functions=len(added),unchanged_old_math_bodies_relocated=len(moves),changed_units=len(unit_relations),relation={"encoded":pin(proof_z),"decoded":pin(proof_raw)},all_original14_limits=profile["original14_limits"],all_inputs_unchanged=True,whole_inverse_equal=True,actual_cpu_seconds=elapsed_cpu,actual_wall_seconds=elapsed,native_or_VM_or_Torch_executed=False,Owner_qualification=False,application_qualification=False,hard_cgroup_qualification=False,limits={"CPU":MAX_CPU,"wall":MAX_WALL,"AS":MAX_AS})
    write(out/"REPORT.json",dump(report))
    return report

def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for n in ("package","entry","frozen","output"):ap.add_argument("--"+n,required=True)
    args=ap.parse_args();report={"schema":"heptatorch.adam-lowp-rankn.complete113.construction.v1","status":"RUNNING"}
    cap()
    try:
        result=construct(args,report);print(json.dumps(result,sort_keys=True));return 0
    except BaseException as e:
        report.update(status="FAIL",error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc(),native_or_VM_or_Torch_executed=False)
        out=Path(args.output)
        if out.is_dir() and not (out/"REPORT.json").exists():write(out/"REPORT.json",dump(report))
        print(json.dumps(report,sort_keys=True),file=sys.stderr);return 1
if __name__=="__main__":raise SystemExit(main())
