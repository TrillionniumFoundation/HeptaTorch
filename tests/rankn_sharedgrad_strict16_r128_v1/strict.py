#!/usr/bin/env python3
"""Compare complete actual Tensor observations with the actual fixed PyTorch process."""
import sys
AUDIT=dict(process_attempts=0)
def audit(event,args):
    if event in ("subprocess.Popen","os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp") or event.startswith(("os.exec","os.spawn")):
        AUDIT["process_attempts"]+=1;raise RuntimeError("strict comparison cannot start a process")
sys.addaudithook(audit)
import argparse
import hashlib
import json
from pathlib import Path
import stat
import traceback
FIELDS=("dtype","element_size","shape","strides","numel","storage_bytes","storage_offset","version",
        "requires_grad","is_leaf","is_view","retains_grad","logical_hex","storage_hex")
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary complete input")
    b=p.read_bytes();z=p.lstat();need(all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable full input")
    return b
def canonical(q):return (json.dumps(q,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated pure comparison")
    p=argparse.ArgumentParser(allow_abbrev=False)
    for n in ("native","reference","output"):p.add_argument("--"+n,type=Path,required=True)
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    result=dict(schema="heptatorch.sharedgrad16.exact14-field-join.r128.v1",status="FAIL",error=None,mismatches=[],snapshots=[],identity_checks=0,none_checks=0,exception_checks=0)
    inputs={}
    def checked(path,wanted=None):
        raw=read(path)
        if wanted is not None:need(pin(raw)==wanted,"whole pinned report "+str(path))
        inputs[str(path)]=pin(raw);return json.loads(raw)
    def compare(label,actual,expected):
        need(set(expected)==set(FIELDS),"all original fourteen independent reference fields")
        observed={k:actual[k] for k in FIELDS}
        mismatched=[k for k in FIELDS if observed[k]!=expected[k]]
        for k in mismatched:result["mismatches"].append(dict(label=label,field=k,actual=observed[k],expected=expected[k]))
        result["snapshots"].append(dict(label=label,fields=len(FIELDS),mismatched=mismatched,
            actual=pin(canonical(observed)),reference=pin(canonical(expected))))
    try:
        outer=checked(a.native/"report.json");need(outer["status"]=="PASS" and outer["process"]["exit_code"]==0,"actual native suite terminal")
        native=checked(a.native/"actual/report.json",outer["actual_report"])
        need(native["status"]=="PASS_ALL16_SHARED_ASSIGNMENT_AND_TWO_PROTOCOL_CONTROLS" and native["cases"]==16
             and native["native_controls"]==2 and len(native["rows"])==18 and not native["failed"],"complete actual18 native population")
        suite=checked(a.reference/"actual/report.json")
        need(suite["status"]=="PASS_COMPLETE_FIXED_TORCH16_SHARED_GRAD_ASSIGNMENTS_AND_FULL_CUSTODY" and suite["cases"]==16
             and suite["private_files"]==17467 and suite["official_members"]==12567
             and suite["entire_before_after_custody_equal"] and suite["all_inputs_unchanged"],"actual fixed full custody")
        reference=checked(a.reference/"actual/actual-provenance/native-reference.json",suite["actual_native_reference"])
        original=checked(a.reference/"actual/actual-provenance/report.json",suite["actual_eleven_report"])
        worker=checked(a.reference/"actual/actual-provenance/rankn-sharedgrad-fixed16-report.json",suite["actual_sharedgrad16_report"])
        need(original["status"]=="PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES"
             and original["actual_process"]["pid"]==reference["actual_process"]["pid"]==worker["actual_process"]["pid"]==suite["process"]["pid"],
             "one actual fixed reference process for original eleven and every new observation")
        need(reference["status"]=="PASS" and reference["cases"]==16 and len(reference["rows"])==16 and reference["failed"]==[]
             and reference["case_source"]==native["case_source"] and worker["rng_unchanged"]
             and worker["observed_successes"]==16 and worker["observed_exceptions"]==4,"same complete frozen literal cases")
        before=read(suite["before"]["path"]);after=read(suite["after"]["path"])
        for key,raw in (("before",before),("after",after)):
            need(pin(raw)=={k:suite[key][k] for k in ("bytes","sha256")},"entire original custody bytes")
            inputs[suite[key]["path"]]=pin(raw)
        need(before==after,"whole actual fixed environment custody before and after")
        warnings=[]
        for n,r in zip(native["rows"][:16],reference["rows"],strict=True):
            need(n["name"]==r["name"] and n["spec"]==r["spec"] and n["status"]=="PASS_NATIVE_GRAD_ASSIGNMENT"
                 and r["status"]=="OBSERVED_ACTUAL_FIXED_TORCH_GRAD_ASSIGNMENT","exact actual case identity")
            need(set(n["inputs"])==set(r["inputs"]) and len(n["operations"])==len(r["operations"])==len(n["spec"]["operations"]),"all inputs and operations")
            for name in r["inputs"]:compare(n["name"]+"/input/"+name,n["inputs"][name],r["inputs"][name])
            for i,(no,ro,op) in enumerate(zip(n["operations"],r["operations"],n["spec"]["operations"],strict=True)):
                label=n["name"]+"/operation/"+str(i)
                need(no["operation"]==ro["operation"]==op and no["native_status"]==op.get("expect_status",0)
                     and bool(ro["exception"])==bool(no["native_status"])==bool(op.get("expect_exception",False)),"actual success and mapped refusal")
                if ro["exception"]:result["exception_checks"]+=1
                for key in ("same_object","is_none"):
                    need(no.get(key)==ro.get(key),"actual Tensor identity or None agreement")
                    if key in ro:result["identity_checks" if key=="same_object" else "none_checks"]+=1
                need(set(no["snapshots"])==set(ro["snapshots"]),"complete observation census")
                for name in ro["snapshots"]:compare(label+"/"+name,no["snapshots"][name],ro["snapshots"][name])
                warnings.extend(dict(case=n["name"],operation=i,**w) for w in ro["warnings"])
        need([r["name"] for r in native["rows"][16:]]==["f32-reserved-padding","f64-reserved-padding"],"two separately scoped native protocol controls")
        need(len({r["actual_pid"] for r in native["rows"]})==18 and suite["process"]["pid"] not in {r["actual_pid"] for r in native["rows"]},"actual independent native processes")
        for collection in (native["inputs"],suite["inputs"],suite["fixed_sources"]):
            for path,wanted in collection.items():
                expected={k:wanted[k] for k in ("bytes","sha256")}
                need(pin(read(path))==expected,"all original native and fixed reference source inputs")
                inputs[path]=expected
        for path,wanted in inputs.items():need(pin(read(path))==wanted,"all complete comparison inputs unchanged")
        need("torch" not in sys.modules and AUDIT==dict(process_attempts=0),"pure comparison with no Torch or native child")
        result.update(status="PASS_EXACT_ALL16_SHARED_GRAD_TENSOR_FIELDS" if not result["mismatches"] else "FAIL_FIELD_MISMATCH",
            cases=16,native_protocol_controls=2,fields_per_snapshot=14,
            snapshot_count=len(result["snapshots"]),fields_compared=14*len(result["snapshots"]),
            source=native["source"],native=native["native"],actual_reference_pid=suite["process"]["pid"],
            native_frames=native["frames"],complete_Owner_endpoints=native["complete_Owner_endpoints"],
            inputs=inputs,all_inputs_unchanged=True,actual_reference_warnings=warnings,
            warning_emission_parity_claimed=False,native_executed=False,Torch_executed=False,audit=AUDIT,
            full_pytorch_rewrite_complete=False)
    except BaseException:result["error"]=traceback.format_exc()
    (a.output/"report.json").write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n")
    print(json.dumps({k:result.get(k) for k in ("status","cases","snapshot_count","fields_compared","identity_checks","none_checks","exception_checks","error")}|dict(mismatches=len(result["mismatches"]))),flush=True)
    return int(result["status"]!="PASS_EXACT_ALL16_SHARED_GRAD_TENSOR_FIELDS")
if __name__=="__main__":raise SystemExit(main())
