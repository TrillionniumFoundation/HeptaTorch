#!/usr/bin/env python3
"""Execute all original 257 numeric cases on one explicitly pinned native image."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys

HERE=Path(__file__).resolve().parent
def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    path=Path(path);a=path.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),"ordinary single-link complete input: "+str(path))
    raw=path.read_bytes();b=path.lstat()
    need(all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input")
    return raw
def save(path,value):
    with Path(path).open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def load(path,name):
    original=read(path);s=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
    need(read(path)==original,"whole imported source unchanged")
    return m
def complete(receipt):
    return receipt.get("started") and receipt.get("stdout_EOF") and receipt.get("stderr_EOF") and not any(receipt.get(k) for k in ("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"))
def verify_fixtures(root,lock):
    rows={r["path"]:r for r in lock["files"]}
    actual=set()
    for p in root.rglob("*"):
        need(not p.is_symlink(),"no indirect fixture entry")
        if p.is_file():actual.add(p.relative_to(root).as_posix())
    need(actual==set(rows),"complete exact original fixture census")
    for rel,row in rows.items():
        raw=read(root/rel)
        need(len(raw)==row["bytes"] and hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==row["blob"],"whole original Git blob "+rel)
        need(stat.S_IMODE((root/rel).stat().st_mode)==row["mode"],"declared physical fixture mode")
        if "sha256" in row:need(pin(raw)["sha256"]==row["sha256"],"additional original SHA256")
    for group,spec in lock["groups"].items():
        raw=read(root/spec["path"])
        need(pin(raw)==spec["source"] and len(json.loads(raw)["cases"])==spec["cases"],"entire original case population "+group)
def verify_reference(root,lock):
    suite_raw=read(root/"report.json")
    need(pin(suite_raw)==lock["suite_pin"],"exact completed fixed reference suite")
    suite=json.loads(suite_raw)
    need(suite["status"]=="PASS_COMPLETE_FIXED_TORCH257_NUMERICS_AND_FULL_CUSTODY" and suite["cases"]==257 and suite["private_files"]==17467 and suite["official_members"]==12567 and suite["entire_before_after_custody_equal"],"whole original reference and custody")
    before=read(root/"complete-private-before.json");after=read(root/"complete-private-after.json")
    need(before==after and pin(before)=={k:suite["before"][k] for k in ("bytes","sha256")} and pin(after)=={k:suite["after"][k] for k in ("bytes","sha256")},"all original before/after custody bytes")
    eleven_raw=read(root/"actual-provenance/report.json")
    need(pin(eleven_raw)==suite["actual_eleven_report"],"same actual original eleven report")
    eleven=json.loads(eleven_raw)
    need(eleven["status"]=="PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES" and len(eleven["oracle_provenance"]["checks"])==11 and all(eleven["oracle_provenance"]["checks"].values()),"all unchanged original eleven predicates")
    need(complete(suite["process"]) and suite["process"]["exit_code"]==0 and suite["process"]["stderr_bytes"]==0,"completed actual fixed-reference child")
    profile=suite["runtime_profile"]
    need(profile["math_dispatch_env"]["ATEN_CPU_CAPABILITY"]=="avx2" and profile["libc"]==["glibc","2.39"],"explicit original AVX2 math reference profile")
    for group,spec in lock["groups"].items():
        raw=read(root/("actual-provenance/"+group+"-reference.json"));q=json.loads(raw)
        need(pin(raw)==lock["reference_pins"][group]==suite["actual_native_reference_groups"][group]["reference"],"whole actual fixed reference "+group)
        need(q["cases"]==spec["cases"] and q["case_source"]==spec["source"] and q["status"]=="PASS" and q["oracle_provenance"]==eleven["oracle_provenance"],"all fixed rows belong to original same-provenance execution")
    return suite
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"unoptimized isolated actual native controller")
    p=argparse.ArgumentParser(allow_abbrev=False)
    for n in ("source-root","reference-root","build","identity","output"):p.add_argument("--"+n,type=Path,required=True)
    a=p.parse_args()
    lock_raw=read(HERE/"fixture-lock.json");lock=json.loads(lock_raw)
    need(lock["reference_profile"]=="avx2_ha","explicit selected reference profile")
    verify_fixtures(a.source_root,lock);reference=verify_reference(a.reference_root,lock)
    identity_raw=read(a.identity);identity=json.loads(identity_raw)
    need(identity["math_profile"]=="avx2_ha" and isinstance(identity["functions"],int) and identity["functions"]>0,"explicit actual image identity")
    source=read(a.build/"runtime.hepta");native=read(a.build/"heptatorch");build_raw=read(a.build/"build.json");build=json.loads(build_raw)
    need(pin(source)["sha256"]==identity["source_sha256"] and pin(native)["sha256"]==identity["native_sha256"] and build["functions"]==identity["functions"] and build["status"]=="PASS_NATIVE_BUILD_ONLY" and build["source_sha256"]==identity["source_sha256"] and build["native_sha256"]==identity["native_sha256"],"complete current source and actual native image")
    process=load(a.source_root/"process.py","unified_profiles_r126_original_process")
    a.output=a.output.absolute();a.output.mkdir(parents=True,exist_ok=False)
    rows=[]
    for group in ("numeric92","boundaries153","nonfinite12"):
        spec=lock["groups"][group];out=a.output/group;out.mkdir()
        argv=[sys.executable,"-I","-S","-B",str(a.source_root/"tests/f64_unary_numeric92_v1/native.py"),"--build",str(a.build),"--identity",str(a.identity),"--reference",str(a.reference_root/("actual-provenance/"+group+"-reference.json")),"--support",str(a.source_root/"tests/f64_clone_input_matmul54_native_v1"),"--output",str(out/"execution")]
        if group!="numeric92":argv+=["--population",str((a.source_root/spec["path"]).parent)]
        save(out/"request.json",dict(argv=argv,cwd=str(a.source_root),timeout_seconds=7200,full_population=spec["cases"],diagnostic_limit=None,source=pin(source),native=pin(native),original_case_and_observer_blobs_unchanged=True))
        logs=out/"process";logs.mkdir()
        receipt=process.execute(argv,logs,7200,cwd=a.source_root,mirror_stderr=True);save(out/"terminal.json",receipt)
        for channel in ("stdout","stderr"):
            need(pin(read(logs/("runner."+channel)))==dict(bytes=receipt[channel+"_bytes"],sha256=receipt[channel+"_sha256"]),"complete actual native streams")
        need(complete(receipt),"all actual native descendants cleaned up")
        report_path=out/"execution/report.json"
        row=dict(group=group,process_exit_code=receipt["exit_code"],status="NO_COMPLETE_REPORT",expected_cases=spec["cases"],frames=0,complete_owner_endpoints=0)
        if report_path.exists():
            raw=read(report_path);report=json.loads(raw)
            need(report["cases"]==report["full_scope"]==spec["cases"] and not report["diagnostic_prefix"] and report["source"]==pin(source) and report["native"]==pin(native),"full actual case population on this exact image")
            row.update({k:report[k] for k in ("status","cases","failed","frames","complete_owner_endpoints")});row["report"]=pin(raw)
            need(bool(receipt["exit_code"])==bool(report["failed"]),"exit code and complete original comparator result agree")
        save(out/"summary.json",row);rows.append(row)
    verify_fixtures(a.source_root,lock);verify_reference(a.reference_root,lock)
    need(read(a.identity)==identity_raw and read(HERE/"fixture-lock.json")==lock_raw and read(a.build/"runtime.hepta")==source and read(a.build/"heptatorch")==native and read(a.build/"build.json")==build_raw,"all complete inputs unchanged after native execution")
    passed=all(r["status"]=="PASS" and r["process_exit_code"]==0 and r["cases"]==r["expected_cases"] and not r["failed"] for r in rows)
    result=dict(schema="heptatorch.unified-profiles.original257.actual.r126.v1",status="PASS_COMPLETE_ORIGINAL257" if passed else "FAIL_COMPLETE_ORIGINAL257",source=pin(source),native=pin(native),build=pin(build_raw),identity=pin(identity_raw),functions=identity["functions"],math_profile=identity["math_profile"],fixture_lock=pin(lock_raw),reference_suite=lock["suite_pin"],cases=sum(r.get("cases",0) for r in rows),full_population=257,groups=rows,frames=sum(r["frames"] for r in rows),complete_owner_endpoints=sum(r["complete_owner_endpoints"] for r in rows),all_original_cases_observers_and_comparisons_unchanged=True,all_complete_inputs_unchanged=True,actual_native_executed=True,Torch_reexecuted=False,prior_image_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    save(a.output/"summary.json",result);print(json.dumps(result,sort_keys=True),flush=True)
    return int(not passed)
if __name__=="__main__":raise SystemExit(main())
