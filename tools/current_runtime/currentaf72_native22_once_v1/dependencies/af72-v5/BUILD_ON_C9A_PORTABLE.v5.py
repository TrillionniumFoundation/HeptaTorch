#!/usr/bin/env python3
"""Portable exact c9a-to-af72 adapter with explicitly versioned aggregate caching.

Only source_derivation.generator and source_derivation.complete_source_relation
may differ in the incoming PROFILE. Every other JSON value, all112 file pins,
all14 limits and the fixed c9a runtime remain identical to the frozen reference.
"""
import argparse, copy, hashlib, json, os, resource, signal, stat, subprocess, sys, time, traceback
from pathlib import Path
FROZEN={
 "EXACT_RETAINED_ABI_JSON.v1.py":(2122,"c283f5a874e44f3b897400905c7f28b1cdf821562c40472e9d7b39660564a297"),
 "PREPARE_COMPLETE_PROFILE_EXACT_ABI.v3.py":(22211,"90c988315603a723569fe906ae36b7deeff6b014b20339892fd7921f65c82840"),
 "AGGREGATE_PARSE_CACHE.py":(4020,"b7a9dd3e1e8e3aadbead36adb7f4ada3a34c73236c7af1d6214a23423c65f0e8"),
 "PREPARE_COMPLETE_PROFILE.py":(18499,"e9ddb12556671e562b1a51514dfa22155e52d4171c9fc6974cc2e21231afbcd2"),
 "REFERENCE_REQUEST.json":(243326,"b00a02bb157806ea4f1dfdb5e70fdbaf61c017a30f307ce9239d4ccee695476d"),
 "REFERENCE_C9A_PROFILE.json":(41657,"e935c9ffcc9f0680a0e271c490641638d90f16eca61ed6bf880210cde6bc4e8b"),
}
SOURCE=(15662283,"c9a069aa59f8e35ea53b35b52b5584ee9af95ad9125b4c5c5997bfc195c6ef2b")
FINAL_SOURCE=(15733074,"af72a8f9e8ce33239852cba3a1bc1c41428a5e4c12f1349006a90b51807de129")
ALLOWED=("generator","complete_source_relation")
def need(v,m):
    if not v:raise AssertionError(m)
def unique(pairs):
    d={}
    for k,v in pairs:
        need(k not in d,"duplicate JSON key "+k);d[k]=v
    return d
def obj(raw):return json.loads(raw,object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in ()).throw(AssertionError("nonfinite JSON "+x)))
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,ensure_ascii=True,allow_nan=False)+"\n").encode()
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def physical(st):
    return {k:getattr(st,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
def read(p,expected=None):
    need(not p.is_symlink(),"no symlink file")
    with p.open("rb") as f:
        a=physical(os.fstat(f.fileno()));need(stat.S_ISREG(a["st_mode"]),"regular full file")
        b=f.read();z=physical(os.fstat(f.fileno()))
    need(a==z and len(b)==a["st_size"],"stable complete bytes "+str(p))
    h=pin(b)
    if expected:
        if isinstance(expected,dict):
            need(h["bytes"]==expected["bytes"] and h["sha256"]==expected["sha256"],"fixed input bytes "+str(p))
        else:need((h["bytes"],h["sha256"])==expected,"fixed complete input "+str(p))
    return b,{"path":str(p),"content":h,"physical_before":a,"physical_after":z}
def save(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
    r,ph=read(p);need(r==b,"complete saved inverse");return ph
def bind_profile(actual_raw,reference_raw):
    actual=obj(actual_raw);reference=obj(reference_raw)
    a=copy.deepcopy(actual);r=copy.deepcopy(reference)
    need(type(a) is dict and type(r) is dict and type(a.get("source_derivation")) is dict,"complete profile objects")
    relation={}
    for k in ALLOWED:
        need(k in a["source_derivation"] and k in r["source_derivation"],"both provenance fields must be present")
        need(type(a["source_derivation"][k]) is dict and type(r["source_derivation"][k]) is dict,"provenance object "+k)
        relation[k]={"before":r["source_derivation"].pop(k),"after":a["source_derivation"].pop(k)}
    # Canonical JSON bytes distinguish false from 0 and integer 1 from floating 1.0.
    need(enc(a)==enc(r),"only the exact two permitted provenance fields may differ")
    need(actual["runtime_qualified"] is False and actual["full_pytorch_rewrite_complete"] is False,"qualification remains false")
    return actual,{"allowed_paths":["source_derivation."+k for k in ALLOWED],"changes":relation,
                   "entire_remainder_type_sensitive_equal":True,"reference":pin(reference_raw),"actual":pin(actual_raw)}
def selfcheck(reference_raw):
    ref=obj(reference_raw);rows=[]
    def run(label,raw,expect):
        try:bind_profile(raw,reference_raw);ok=True;error=None
        except (AssertionError,ValueError,TypeError,KeyError) as e:ok=False;error=str(e)
        need(ok==expect,"strict profile fixture "+label)
        rows.append({"label":label,"accepted":ok,"expected_accept":expect,"actual_error":error,"full_candidate_json":raw.decode()})
    run("unchanged-real-reference",reference_raw,True)
    for label,keys in (("only-generator",("generator",)),("only-relation",("complete_source_relation",)),("both-provenance",ALLOWED)):
        x=copy.deepcopy(ref)
        for k in keys:x["source_derivation"][k]={"actual_new_provenance_fixture":k,"scope":"helper-only, not physical-source observation"}
        run(label,enc(x),True)
    tests=[]
    x=copy.deepcopy(ref);first=sorted(x["files"])[0];x["files"][first]["sha256"]="0"*64;tests.append(("file-content-pin",x))
    x=copy.deepcopy(ref);x["source_counts"]["functions"]+=1;tests.append(("source-population",x))
    x=copy.deepcopy(ref);x["original14_limits"]["image_bytes"]+=1;tests.append(("original-image-cap",x))
    x=copy.deepcopy(ref);x["builder"]["bytes"]+=1;tests.append(("original-builder",x))
    x=copy.deepcopy(ref);x["stack_inspector"]["sha256"]="0"*64;tests.append(("original-inspector",x))
    x=copy.deepcopy(ref);x["runtime_qualified"]=True;tests.append(("runtime-qualification",x))
    x=copy.deepcopy(ref);x["runtime_qualified"]=0;tests.append(("false-versus-integer-zero",x))
    x=copy.deepcopy(ref);x["source_derivation"]["full_SOURCE_admission"]=True;tests.append(("SOURCE-qualification",x))
    x=copy.deepcopy(ref);x["source_derivation"]["removed_total_dead_scalar_operations"]+=1;tests.append(("original263-population",x))
    x=copy.deepcopy(ref);x["source_derivation"]["parent_profile"]["sha256"]="0"*64;tests.append(("parent-provenance",x))
    x=copy.deepcopy(ref);x["unexpected_extra"]=False;tests.append(("unknown-top-level-field",x))
    x=copy.deepcopy(ref);del x["source_derivation"]["generator"];tests.append(("missing-allowed-field",x))
    x=copy.deepcopy(ref);x["source_derivation"]["generator"]=None;tests.append(("provenance-null",x))
    for label,x in tests:run(label,enc(x),False)
    run("duplicate-json-key",b'{"runtime_qualified":false,"runtime_qualified":false}',False)
    return rows
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--package",required=True);ap.add_argument("--frozen",required=True)
    ap.add_argument("--output",required=True);ap.add_argument("--self-check-only",action="store_true");a=ap.parse_args()
    out=Path(a.output);out.mkdir(parents=True,exist_ok=False)
    resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));os.nice(19-os.nice(0))
    started=time.monotonic();cpu=time.process_time();deadline=started+20
    def alarm(*_):raise TimeoutError("portable adapter 20-second outer boundary")
    signal.signal(signal.SIGALRM,alarm);signal.alarm(20)
    report={"schema":"heptatorch.c9a-to-af72.portable-exact-profile-adapter.v1","status":"FAIL",
            "original_constructor_changed":True,"historical_original_constructor_retained":True,"constructor_algorithm_change":"exact raw-byte aggregate cache; complete signature-pair ABI JSON templates preserving every witness byte; immutable source identity reuse; full stage timing","source_VM_executed":False,"native_executed":False,"Torch_executed":False,
            "runtime_qualified":False,"Owner_qualified":False,"original_child_limits":{"CPU":10,"wall":15,"AS":268435456,"nice":19},
            "adapter_limits":{"CPU":10,"outer_wall":20,"AS":268435456,"nice":19}}
    proc=None;ended=False;stdout=b"";stderr=b""
    try:
        frozen=Path(a.frozen).resolve(strict=True);package=Path(a.package).resolve(strict=True)
        raw={};fr={}
        for name,want in FROZEN.items():raw[name],fr[name]=read(frozen/name,want)
        template=obj(raw["REFERENCE_REQUEST.json"])
        need(template["controller"].encode()==raw["PREPARE_COMPLETE_PROFILE.py"],"whole original controller in original request")
        fixtures=selfcheck(raw["REFERENCE_C9A_PROFILE.json"])
        save(out/"STRICT_PROFILE_FIXTURES.json",enc(fixtures))
        original_profile=obj(raw["REFERENCE_C9A_PROFILE.json"])
        actual_raw,profile_ph=read(package/"PROFILE.json")
        P,relation=bind_profile(actual_raw,raw["REFERENCE_C9A_PROFILE.json"])
        save(out/"COMPLETE_PROFILE_PROVENANCE_RELATION.json",enc({"reference_full":original_profile,"actual_full":P,**relation}))
        report.update(frozen_inputs=fr,actual_parent_profile=profile_ph,strict_profile_fixture_count=len(fixtures),
                      strict_profile_positive=sum(x["accepted"] for x in fixtures),strict_profile_refusals=sum(not x["accepted"] for x in fixtures))
        if a.self_check_only:
            report["status"]="PASS_STRICT_PROFILE_HELPER_ONLY_NO_SOURCE_CONSTRUCTOR"
        else:
            expected=dict(original_profile["files"])
            expected[original_profile["builder"]["path"]]=original_profile["builder"]
            expected[original_profile["stack_inspector"]["path"]]=original_profile["stack_inspector"]
            need(len(expected)==112,"exact112 non-PROFILE roles")
            paths={str(p.relative_to(package)) for p in package.rglob("*") if p.is_file()}
            need(paths==set(expected)|{"PROFILE.json"},"complete113 population")
            bindings=[]
            for name,want in sorted(expected.items()):
                b,ph=read(package/name,want);bindings.append({"relative_path":name,**ph})
            runtime_path="source82/tools/current_runtime/source/runtime.hepta"
            rb,rp=read(package/runtime_path,SOURCE)
            need(template["parent_runtime"]=={"bytes":len(rb),"sha256":pin(rb)["sha256"]},"fixed original two-field c9a aggregate identity")
            save(out/"ALL112_BEFORE_BINDINGS.json",enc(bindings))
            q=copy.deepcopy(template);q["parent_package"]=str(package);q["output"]=str(out/"constructed");q["parent_profile"]=pin(actual_raw)
            q["controller"]=raw["PREPARE_COMPLETE_PROFILE_EXACT_ABI.v3.py"].decode();q["aggregate_parse_cache"]=raw["AGGREGATE_PARSE_CACHE.py"].decode();q["abi_json_encoder"]=raw["EXACT_RETAINED_ABI_JSON.v1.py"].decode()
            inverse=copy.deepcopy(q)
            for k in ("parent_package","output","parent_profile","controller"):inverse[k]=template[k]
            del inverse["aggregate_parse_cache"];del inverse["abi_json_encoder"]
            need(enc(inverse)==enc(template),"only four replaced roles and two complete pure helper sources added")
            req=enc(q);save(out/"ACTUAL_REQUEST.json",req)
            save(out/"COMPLETE_REQUEST_REBINDING.json",enc({"before":template,"after":q,"only_changed_roles":["parent_package","output","parent_profile","controller","aggregate_parse_cache","abi_json_encoder"],"whole_inverse":True}))
            argv=[sys.executable,"-I","-B","-S",str(frozen/"PREPARE_COMPLETE_PROFILE_EXACT_ABI.v3.py")]
            save(out/"ORIGINAL_CONSTRUCTOR_REQUEST.json",enc({"argv":argv,"stdin":pin(req),"original_child_limits":report["original_child_limits"],"absolute_outer_seconds":20,"retry_count":0}))
            child_before=resource.getrusage(resource.RUSAGE_CHILDREN)
            proc=subprocess.Popen(argv,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=str(out),start_new_session=True)
            try:
                stdout,stderr=proc.communicate(req,timeout=max(.001,deadline-time.monotonic()))
                ended=True
            except subprocess.TimeoutExpired:
                report["outer_timeout"]=True
                os.killpg(proc.pid,signal.SIGKILL)
                stdout,stderr=proc.communicate(timeout=5);ended=True
            child_after=resource.getrusage(resource.RUSAGE_CHILDREN)
            terminal={"actual_child_user_cpu_seconds":child_after.ru_utime-child_before.ru_utime,"actual_child_system_cpu_seconds":child_after.ru_stime-child_before.ru_stime,"actual_child_maxrss_native_units":child_after.ru_maxrss,"pid":proc.pid,"argv":argv,"returncode":proc.returncode,"stdout_eof":ended,"stderr_eof":ended,"reaped":ended,"retry_count":0,"timed_out":bool(report.get("outer_timeout"))}
            save(out/"ORIGINAL_CONSTRUCTOR_TERMINAL.json",enc(terminal))
            need(ended and proc.returncode==0 and not stderr and not report.get("outer_timeout"),"real original source constructor terminal")
            rr,rph=read(out/"constructed/evidence/REPORT.json");R=obj(rr)
            need(R["status"]=="PASS_COMPLETE_FINAL96_ON_FIXED4483_SOURCE_PROFILE_ORIGINAL64_GATES_ONLY","original full64 source report")
            need(R["actual_source_constructor"]==pin(raw["PREPARE_COMPLETE_PROFILE_EXACT_ABI.v3.py"]) and R["aggregate_cache_source"]==pin(raw["AGGREGATE_PARSE_CACHE.py"]),"complete actual new controller and exact cache identity")
            cache=R["aggregate_parse_cache"]
            need(cache["original_aggregate_calls"]==2 and cache["aggregate_cache_hits"]==2 and cache["unit_original_calls"]==130,"all four aggregate requests and 130 original unit parses")
            need(cache["all_unit_parses_uncached"] is True and cache["every_successful_aggregate_return_is_deepcopy"] is True and cache["qualification_granted"] is False,"cache scope and independent original gates")
            need(R["exact_ABI_JSON_source"]==pin(raw["EXACT_RETAINED_ABI_JSON.v1.py"]),"complete serializer identity")
            need(R["complete_ABI_witness"]["bytes"]==6518492 and R["complete_ABI_witness"]["sha256"]=="7126c7fa001abe9ee7a3923a5fd0ceedd86b221c6cccb1fce8004ede0d846115","all4483 witness exact historical bytes")
            need(R["complete_ABI_serialization_stats"]["rows"]==4483 and R["complete_ABI_serialization_stats"]["each_actual_function_name_serialized"]==4483,"complete per-function ABI proof population")
            observed=obj(stdout);need(observed["report"]==pin(rr) and observed["status"]==R["status"],"actual stdout binds full original report")
            need(R["source"]["bytes"]==FINAL_SOURCE[0] and R["source"]["sha256"]==FINAL_SOURCE[1],"same whole final af72")
            need(R["observed"]["CPU"]==[10,10] and R["observed"]["AS"]==[268435456,268435456] and R["observed"]["nice"]==19,"original resources unchanged")
            need(R["cpu_seconds"]<=10 and R["elapsed_seconds"]<=15,"actual original resource admissions")
            need(terminal["actual_child_user_cpu_seconds"]+terminal["actual_child_system_cpu_seconds"]<=10,"actual complete waited child CPU including final report remains within original10")
            after=[]
            for row in bindings:
                b,ph=read(package/row["relative_path"],row["content"]);need(ph["physical_before"]==row["physical_after"],"complete parent content/physical inverse")
                after.append({"relative_path":row["relative_path"],**ph})
            apr,aph=read(package/"PROFILE.json",pin(actual_raw));need(apr==actual_raw and aph["physical_before"]==profile_ph["physical_after"],"actual new parent PROFILE unchanged")
            save(out/"ALL112_AFTER_BINDINGS.json",enc(after))
            for name,want in FROZEN.items():
                b,ph=read(frozen/name,want);need(b==raw[name] and ph["physical_before"]==fr[name]["physical_after"],"frozen control physical inverse")
            need(time.monotonic()<=deadline,"complete adapter outer boundary")
            report.update(status="PASS_PORTABLE_EXACT_C9A_TO_AF72_SOURCE_CONSTRUCTION_ONLY",original_result=rph,
                          new_profile=R["candidate_profile"],source=R["source"],new_package=str(out/"constructed/package"),
                          new_full113_source_gate=True,complete_parent_113_before_after=True,aggregate_parse_cache=cache,
                          actual_source_constructor=R["actual_source_constructor"],historical_source_constructor=R["historical_source_constructor"],
                          source_phase_timings=R["phase_timings"],source_operation_costs=R["unchanged_operation_costs"],complete_ABI_witness=R["complete_ABI_witness"],
                          complete_ABI_serialization_stats=R["complete_ABI_serialization_stats"])
    except BaseException as e:
        report.update(exception_type=type(e).__name__,exception=str(e),traceback=traceback.format_exc())
        if proc is not None and not ended:
            try:os.killpg(proc.pid,signal.SIGKILL)
            except ProcessLookupError:pass
            try:stdout,stderr=proc.communicate(timeout=5);ended=True
            except BaseException as cleanup:report["cleanup_error"]=str(cleanup)
    report.update(stdout=save(out/"STDOUT.bin",stdout),stderr=save(out/"STDERR.bin",stderr),
                  elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,
                  observed_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),observed_AS=list(resource.getrlimit(resource.RLIMIT_AS)),
                  nice=os.nice(0),python=sys.version,aggregate_cgroup_observed=False)
    if report["elapsed_seconds"]>20:report["status"]="FAIL_ADAPTER_OUTER_ADMISSION"
    save(out/"REPORT.json",enc(report));signal.alarm(0)
    print(json.dumps({"status":report["status"],"report":pin(enc(report)),"new_package":report.get("new_package")},sort_keys=True),flush=True)
    return 0 if report["status"].startswith("PASS_") else 1
if __name__=="__main__":sys.exit(main())
