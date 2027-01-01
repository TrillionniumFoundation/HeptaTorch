#!/usr/bin/env python3
"""Materialize and independently check the exact ee60 -> 6e6f5e full package.
No compiler, linker, VM, Torch, Owner transaction or qualification is executed.
"""
import argparse,ast,copy,hashlib,json,os,resource,signal,stat,sys,time,traceback,types
from pathlib import Path
PARENT_PROFILE=(24432,"aa10d68ab83cc72d5c46603ede83db0c602df839f9d7f92b603e7f33f0201ba7")
NEW_PROFILE=(26534,"bc98e5e293a014633570d8125b4715729844e8bc8557b57f582ca5d2b9f7ca2a")
OLD_ENTRY=(11421,"9f1cd7a2e1701aef49383beed8da0cf07d2cfb2ee635d46c47ba38757a3ff8b3")
NEW_ENTRY=(11421,"20935db543c8eafe3a6e5825d6dc8bb23e00a9a919a8a8a2225f5d6af7c56320")
DERIVATIONS=(8576,"1b52855a960738987cc34736c60e0393d030b710af3f1f25b40b885fe6e4260a")
OLD_RUNTIME=(15674964,"ee60db8a9d188540dea6ab39c65a09a91ea0697a37271a01a4fa092a84de95e2")
NEW_RUNTIME=(15674964,"6e6f5e92532f2b72526d09a9d60b9f11d1323ba1d2bb311ebe482f14aa40defd")
OLD_MANIFEST=(12305,"a604a69c2ce3936030a8455240527985744d423972727ae951039b7423561bbd")
NEW_MANIFEST=(12332,"5e3b53767bbf90dcfd50fd4fbe008516a0e8a9f381309f0b14e07d49dc17bfd1")
OLD_UNIT=(525098,"1452825773c64a92c878f4de6506daa77feefa95d91747b3c41cf078a61bd8ce")
NEW_UNIT=(525098,"1c0a3eab36b7c91355780982ec869b5edecc26b051b7cbb434f0eaf2d65f30dc")
BEFORE=(1910,"e525afebac519dea2ed5be95e78a39e96476c3d4642daf4d9297c2d7aa7aa69c")
AFTER=(1910,"93990ca0dff524924a4a36096759e164b53a189b5cef4ef68e4f19a950cf5985")
SOURCE="source82/tools/current_runtime/source/"
CHANGED=[SOURCE+"manifest.json",SOURCE+"runtime.hepta",SOURCE+"units/scan3920v1_04.hepta"]
def need(value,message):
    if not value:raise AssertionError(message)
def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def identity(raw):
    return dict(pin(raw),git_blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())
def enc(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def parse(raw):
    def unique(pairs):
        out={}
        for key,value in pairs:need(key not in out,"duplicate JSON key");out[key]=value
        return out
    return json.loads(raw,object_pairs_hook=unique)
def clean(path):
    path=Path(os.path.abspath(path))
    need(all(not q.is_symlink()for q in(path,*path.parents)),"no symlink component")
    return path
def version(s):
    return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_uid,s.st_gid,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(path,wanted=None):
    path=clean(path)
    with path.open("rb")as f:
        before=os.fstat(f.fileno());need(stat.S_ISREG(before.st_mode),"regular complete input")
        raw=f.read();after=os.fstat(f.fileno())
    need(version(before)==version(after)==version(path.stat())and len(raw)==before.st_size,"stable complete input")
    if wanted:need((len(raw),hashlib.sha256(raw).hexdigest())==tuple(wanted),"exact whole input "+str(path))
    return raw,version(after)
def put(path,raw):
    path=clean(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
    after,v=read(path);need(after==raw,"complete output readback")
    return dict(path=str(path),**identity(raw),physical_version=v)
def module(name,raw,path):
    ast.parse(raw,filename=str(path))
    m=types.ModuleType(name);m.__file__=str(path)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__)
    return m
def audit(event,args):
    if event in("subprocess.Popen","os.system","os.exec","os.posix_spawn")or event.startswith("socket."):
        raise PermissionError("source-only package preparation forbids child/native/network: "+event)
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for name in("parent","source","controls","output"):ap.add_argument("--"+name,type=Path,required=True)
    a=ap.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"original assertion-enabled isolated Python")
    resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    os.nice(max(0,19-os.nice(0)))
    def alarm(*_):raise TimeoutError("package source check 120-second worker bound")
    signal.signal(signal.SIGALRM,alarm);signal.alarm(120);sys.addaudithook(audit)
    started=time.monotonic();cpu=time.process_time()
    parent,source,controls,output=map(clean,(a.parent,a.source,a.controls,a.output))
    need(not output.exists()and all(p not in output.parents and output not in p.parents for p in(parent,source,controls)),"fresh output outside inputs")
    output.mkdir(mode=0o700)
    report={"schema":"heptatorch.current4483.public-sgd-zero-stride.full113-package-check.v1","status":"RUNNING",
       "native_executed":False,"VM_executed":False,"Torch_executed":False,"Owner_transaction_executed":False,
       "full_SOURCE_admission":False,"Core_gate_grant_issued":False,"runtime_qualified":False,
       "parent_native_qualification_inherited":False,"global_default_qualifications":0,
       "explicit_R53_current110_same_nonadditive_qualifications":2,"original_denominators":[2590,688,17]}
    watched={}
    def bind(path,wanted=None):
        path=clean(path);raw,v=read(path,wanted)
        row=dict(path=str(path),**identity(raw),physical_version=v)
        if str(path)in watched:need(watched[str(path)]==row,"same complete watched role")
        watched[str(path)]=row
        return raw
    old=new=None;code=1
    try:
        plan=parse(bind(controls/"COMPLETE_DERIVATIONS.json",DERIVATIONS))
        checked_relations=[]
        for row in plan["controllers"]:
            original=bind(controls/row["original_path"],(row["original"]["bytes"],row["original"]["sha256"])).decode()
            candidate=bind(controls/row["candidate_path"],(row["candidate"]["bytes"],row["candidate"]["sha256"])).decode()
            forward=original
            for edit in row["edits"]:
                need(forward.count(edit["old"])==edit["occurrences"],"exact forward population")
                forward=forward.replace(edit["old"],edit["new"])
            need(forward==candidate,"whole controller forward")
            inverse=candidate
            for edit in reversed(row["edits"]):
                need(inverse.count(edit["new"])==edit["occurrences"],"exact inverse population")
                inverse=inverse.replace(edit["new"],edit["old"])
            need(inverse==original,"whole controller inverse")
            ast.parse(candidate);checked_relations.append(dict(role=row["role"],edits=len(row["edits"]),whole_forward=True,whole_inverse=True))
        parent_raw=bind(controls/"original/PROFILE.json",PARENT_PROFILE)
        new_raw=bind(controls/"candidate/PROFILE.json",NEW_PROFILE)
        old_profile,new_profile=parse(parent_raw),parse(new_raw)
        need(set(old_profile)==set(new_profile),"same full profile field set")
        need(sorted(k for k in old_profile if old_profile[k]!=new_profile[k])==["files","name","source_derivation"],"only three explicit profile fields")
        need(set(old_profile["files"])==set(new_profile["files"])and len(new_profile["files"])==110,"same complete110 source population")
        need(sorted(k for k in old_profile["files"]if old_profile["files"][k]!=new_profile["files"][k])==CHANGED,"exact three changed complete members")
        sd=new_profile["source_derivation"]
        need(sd["parent_source_derivation"]==old_profile["source_derivation"],"all parent source provenance retained")
        need(sd["runtime_chain"]==old_profile["source_derivation"]["runtime_chain"]+[dict(bytes=NEW_RUNTIME[0],sha256=NEW_RUNTIME[1])],"one exact appended source identity")
        need(sd["changed_functions"]==["tb221_contiguous"]and sd["unchanged_source_members"]==107,"one function /107 unchanged inputs")
        need(sd["native_qualification"]is None and sd["parent_native_qualification_inherited"]is False and sd["Owner_transaction_qualification"]is False,"no inherited runtime or Owner authority")
        need(new_profile["expected_native_sha256"]is None and new_profile["source_origin_index"]is None and new_profile["runtime_qualified"]is False and new_profile["full_pytorch_rewrite_complete"]is False,"candidate not runtime qualified")
        old_path=controls/"original/ENTRY.py";new_path=controls/"candidate/ENTRY.py"
        old=module("_exact_ee60_entry",bind(old_path,OLD_ENTRY),old_path)
        new=module("_exact_6e6_entry",bind(new_path,NEW_ENTRY),new_path)
        parent_state=old.load(parent)
        need(parent_state["data"]["PROFILE.json"]==parent_raw,"actual parent profile exact")
        parent_check=old.check(parent_state)
        report["parent_source_check"]=parent_check
        before=bind(controls/"before/tb221_contiguous.hepta",BEFORE);after=bind(controls/"after/tb221_contiguous.hepta",AFTER)
        oldline=b"  b43:bool = compare.gt(b41,b42)\n";newline=b"  b43:bool = compare.ge(b41,b42)\n"
        need(before.count(oldline)==1 and before.replace(oldline,newline)==after and after.replace(newline,oldline)==before,"entire one-comparison function inverse")
        parent_runtime=parent_state["data"][SOURCE+"runtime.hepta"]
        parent_unit=parent_state["data"][SOURCE+"units/scan3920v1_04.hepta"]
        need((len(parent_runtime),hashlib.sha256(parent_runtime).hexdigest())==OLD_RUNTIME,"actual ee60 parent runtime")
        need((len(parent_unit),hashlib.sha256(parent_unit).hexdigest())==OLD_UNIT,"actual parent complete unit04")
        candidate_runtime=bind(source/"runtime.hepta",NEW_RUNTIME);candidate_unit=bind(source/"units/scan3920v1_04.hepta",NEW_UNIT)
        for original,candidate in((parent_runtime,candidate_runtime),(parent_unit,candidate_unit)):
            need(original.count(before)==1 and candidate.count(after)==1 and original.replace(before,after)==candidate and candidate.replace(after,before)==original,"whole runtime/unit exact inverse")
        parent_manifest=parent_state["data"][SOURCE+"manifest.json"];candidate_manifest=bind(source/"manifest.json",NEW_MANIFEST)
        need(parent_manifest==bind(controls/"original/manifest.json",OLD_MANIFEST),"actual exact parent manifest")
        need(candidate_manifest==bind(controls/"candidate/manifest.json",NEW_MANIFEST),"actual exact candidate manifest")
        m=parse(parent_manifest);nm=copy.deepcopy(m);nm["name"]+="__public_sgd_zero_stride_v1";nm["runtime"]["sha256"]=NEW_RUNTIME[1]
        target=[x for x in nm["units"]if x["name"]=="scan3920v1_04"];need(len(target)==1,"one unit04 entry")
        target[0]["sha256"]=NEW_UNIT[1]
        need(enc(nm)==candidate_manifest and enc(m)==parent_manifest,"complete manifest limited three-field relation")
        application=parse(bind(source/"APPLICATION_REPORT.json"))
        need(application["schema"]=="current4483.public-sgd-empty-zero-strides.actual-apply-full64.v1"and application["status"]=="PASS_COMPLETE_CANDIDATE_TREE_APPLIED_AND_ORIGINAL_BUILDER_RECHECKED","actual full64 source application report")
        need(application["runtime_before"]==pin(parent_runtime)and application["runtime_after"]==pin(candidate_runtime)and application["manifest_after"]==pin(candidate_manifest),"actual application identities")
        need(application["units"]==64 and application["unchanged_units"]==63 and application["unchanged_functions"]==4482 and application["whole_runtime_and_unit_inverse"]is True and application["native_compiler_or_linker_executed"]is False,"complete original application obligations")
        need(application["limits"]==new_profile["original14_limits"]and len(application["limits"])==14,"all original fourteen exact limits")
        destination=output/"package";destination.mkdir(mode=0o700)
        all_rows=dict(new_profile["files"])
        for role in("builder","stack_inspector"):
            row=new_profile[role];need(row["path"]not in all_rows,"unique unchanged active helper")
            all_rows[row["path"]]={k:row[k]for k in("bytes","sha256")}
        need(len(all_rows)==112,"110 source plus two active helpers")
        installed=[]
        for name,wanted in sorted(all_rows.items()):
            raw=bind(source/name[len(SOURCE):],(wanted["bytes"],wanted["sha256"]))if name in CHANGED else parent_state["data"][name]
            need(pin(raw)==wanted,"full installed logical role")
            installed.append(dict(role=name,**put(new.relative(destination,name),raw),derived=name in CHANGED))
        installed.append(dict(role="PROFILE.json",**put(destination/"PROFILE.json",new_raw),derived=True))
        need({p.relative_to(destination).as_posix()for p in destination.rglob("*")if p.is_file()}==set(all_rows)|{"PROFILE.json"},"exact113 output membership")
        candidate_state=new.load(destination);candidate_check=new.check(candidate_state)
        report["candidate_source_check"]=candidate_check
        for key in("functions","blocks","instructions","units_planned","complete_core_bodies_matched","global_exports","module_dependencies"):
            need(parent_check["source"][key]==candidate_check["source"][key],"unchanged complete source counts/ABI/DAG "+key)
        need(parent_check["original14_limits"]==candidate_check["original14_limits"],"unchanged original14")
        cross=[]
        for label,entry,path in(("old-entry-new-profile",old,destination),("new-entry-old-profile",new,parent)):
            try:entry.load(path)
            except ValueError as error:
                need("regular file with exact size required" in str(error)or "source identity mismatch" in str(error),"real profile identity rejection")
                cross.append(dict(label=label,rejected=True,error_type=type(error).__name__,error=str(error)))
            else:raise AssertionError("cross-profile source accepted")
        old.recheck(parent_state);new.recheck(candidate_state)
        for row in watched.values():
            raw,v=read(Path(row["path"]),(row["bytes"],row["sha256"]));need(v==row["physical_version"]and identity(raw)["git_blob_sha"]==row["git_blob_sha"],"every watched physical role unchanged")
        complete={"schema":"heptatorch.current4483.public-sgd-zero-stride.complete113-binding.v1","rows":installed,"source_files":110,"active_files":113,
            "original14_limits":candidate_check["original14_limits"],"source":candidate_check["source"],"parent_profile":identity(parent_raw),"candidate_profile":identity(new_raw),
            "whole_runtime_and_unit_inverse":True,"unchanged_source_files":107,"unchanged_active_helpers":2,"native_executed":False,"runtime_qualified":False}
        report["complete_binding"]=put(output/"COMPLETE113_BINDING.json",enc(complete))
        report["controller_relations"]=checked_relations;report["cross_profile_refusals"]=cross
        report["all_parent_and_candidate_inputs_unchanged"]=True
        report["status"]="PASS_EXACT_EE60_TO_6E6_FULL113_SOURCE_PACKAGE_ONLY";code=0
    except BaseException as error:
        report["status"]="FAIL";report["error"]={"type":type(error).__name__,"message":str(error),"traceback":traceback.format_exc()}
    finally:
        report["watched_inputs"]=list(watched.values())
        report["elapsed_seconds"]=time.monotonic()-started;report["CPU_seconds"]=time.process_time()-cpu
        report["limits_observed"]={"CPU":list(resource.getrlimit(resource.RLIMIT_CPU)),"AS":list(resource.getrlimit(resource.RLIMIT_AS)),"nice":os.nice(0),"alarm_seconds":120,"aggregate_cgroup_qualification":False}
        report["maximum_rss_native_units"]=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        r=put(output/"REPORT.json",enc(report));signal.alarm(0)
        print(json.dumps({"status":report["status"],"report":r},sort_keys=True),flush=True)
    return code
if __name__=="__main__":raise SystemExit(main())
