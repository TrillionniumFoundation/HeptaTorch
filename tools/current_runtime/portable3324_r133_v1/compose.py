#!/usr/bin/env python3
"""Rebuild the complete native 3324 HIA source and dense builder from a checkout."""
import argparse, hashlib, importlib.util, json, os, stat, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
def need(ok,message):
    if not ok: raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    path=Path(path);a=path.lstat()
    need(stat.S_ISREG(a.st_mode) and not path.is_symlink() and a.st_nlink==1,"whole ordinary source")
    raw=path.read_bytes();b=path.lstat()
    need(all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"source changed during read")
    return raw
def save(path,value):
    with Path(path).open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def module(path,name):
    raw=read(path);sp=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
    need(read(path)==raw,"loaded whole module unchanged");return m
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated checkout producer")
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    os.umask(0o022);a.output=a.output.absolute();a.output.mkdir(parents=True,exist_ok=False)
    lock_raw=read(HERE/"inputs-lock.json");lock=json.loads(lock_raw)
    for rel,want in lock["files"].items():
        need(not Path(rel).is_absolute() and ".." not in Path(rel).parts,"contained source input")
        need(pin(read(ROOT/rel))==want,"complete checkout input: "+rel)
    old_lock_raw=read(ROOT/"tools/current_runtime/portable3294_r129_v1/inputs-lock.json")
    old_lock=json.loads(old_lock_raw)
    need(len(old_lock["files"])==671 and all(lock["files"].get(n)==v for n,v in old_lock["files"].items()),"all original 671 source pins preserved")
    policy_raw=read(HERE/"component-lock.json");policy=json.loads(policy_raw)
    inverse=json.loads(read(HERE/"build-inverse.json"))
    original=read(ROOT/"tools/current_runtime/portable3294_r129_v1/build.py");derived=read(HERE/"build.py")
    need(pin(original)==inverse["original"] and pin(derived)==inverse["derived"],"whole paired builder identities")
    restored=derived
    for row in reversed(inverse["edits"]):
        at=row["offset"];before=row["before"].encode();after=row["after"].encode()
        need(restored[at:at+len(after)]==after,"whole builder inverse position")
        restored=restored[:at]+before+restored[at+len(after):]
    need(restored==original,"whole original paired builder recovered")
    supervisor=ROOT/"tools/current_runtime/unified_profiles_r126_v1/process.py"
    need(pin(read(supervisor))==policy["supervisor"],"sealed process supervisor")
    process=module(supervisor,"portable3324_unchanged_process");stages=[]
    def run(label,script,arguments):
        logs=a.output/"processes"/label;logs.mkdir(parents=True,exist_ok=False)
        argv=[sys.executable,"-I","-S","-B",str(script),*map(str,arguments)]
        save(logs/"request.json",dict(argv=argv,cwd=str(ROOT),timeout_seconds=1800))
        t=process.execute(argv,logs,1800,cwd=ROOT,mirror_stderr=True);save(logs/"terminal.json",t);stages.append(dict(stage=label,terminal=t))
        for ch in ("stdout","stderr"):
            need(pin(read(logs/("runner."+ch)))==dict(bytes=t[ch+"_bytes"],sha256=t[ch+"_sha256"]),"complete phase stream")
        need(t["started"] and t["exit_code"]==0 and t["stdout_EOF"] and t["stderr_EOF"] and t["stderr_bytes"]==0
             and not any(t.get(k) for k in ("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),"failed complete producer: "+label)
        print(json.dumps(dict(phase=label,exit_code=0)),flush=True)
    root=ROOT/"tools/current_runtime";baseline=a.output/"baseline3294";scalar=a.output/"scalar3308"
    joint=a.output/"joint3323";owner=a.output/"owner3324";dense=a.output/"dense"
    run("complete-checkout3294",root/"portable3294_r129_v1/compose.py",["--output",baseline])
    br=json.loads(read(baseline/"source-admission.json"))
    need(br["status"]=="PASS_COMPLETE_CHECKOUT_SOURCE" and br["source_from_complete_checkout_only"]
         and br["all_original633_inputs_unchanged"] and br["whole_parent_inverse"],"complete original checkout gate")
    run("original-scalar3308",root/"scalartype3308_r130_v2/compose.py",["--parent",baseline/"aggregate.hepta","--output",scalar])
    run("original-joint3323",root/"joint3323_r130_v1/compose.py",["--parent",scalar/"aggregate.hepta","--component-parent",baseline/"native3268/aggregate.hepta","--output",joint])
    run("original-owner3324",root/"scalartype_reply3324_r131_v1/compose.py",["--parent",joint/"aggregate.hepta","--builder-root",ROOT,"--output",owner])
    run("exact-limit-partition",root/"dense_partition_r132_v1/compose.py",["--parent",owner/"aggregate.hepta","--builder-root",owner/"builder","--output",dense])
    reports={}
    for label,directory,filename in (("baseline3294",baseline,"source-admission.json"),("scalar3308",scalar,"report.json"),("joint3323",joint,"report.json"),("owner3324",owner,"report.json")):
        raw=read(directory/"aggregate.hepta");rr=read(directory/filename);r=json.loads(rr)
        need(pin(raw)==policy["sources"][label] and r["source"]==pin(raw) and r["whole_parent_inverse"],"whole actual component: "+label)
        need(r["status"]==("PASS_COMPLETE_CHECKOUT_SOURCE" if label=="baseline3294" else "PASS_COMPLETE_SOURCE_ONLY"),"original component gate")
        reports[label]=pin(rr)
    dr_raw=read(dense/"report.json");dr=json.loads(dr_raw)
    source=read(dense/"aggregate.hepta")
    need(dr["status"]=="PASS_COMPLETE_SOURCE_ONLY" and pin(source)==policy["unified_source"]
         and source==read(owner/"aggregate.hepta") and dr["whole_original_partition_inverse"]
         and dr["all3324_original_HIA_functions_unchanged"] and dr["variants"]["base"]["dense_units"]==policy["units"]
         and dr["variants"]["base"]["legacy_units"]==63 and dr["owners"]==policy["owners"],"whole unchanged dense runtime")
    for rel,want in dr["derived_builder"].items():need(pin(read(dense/"builder"/rel))==want,"entire derived builder source")
    reports["dense"]=pin(dr_raw)
    checker=module(root/"scalartype_reply3324_r131_v1/basis-source-checker.py","portable3324_source_checker")
    functions=checker.functions(source);need(len(functions)==3324,"full final HIA function population")
    for name,body in functions.items():checker.check_function(name,body)
    need(read(HERE/"inputs-lock.json")==lock_raw and read(HERE/"component-lock.json")==policy_raw
         and read(ROOT/"tools/current_runtime/portable3294_r129_v1/inputs-lock.json")==old_lock_raw,"all original policies unchanged")
    for rel,want in lock["files"].items():need(pin(read(ROOT/rel))==want,"complete final checkout input: "+rel)
    (a.output/"aggregate.hepta").write_bytes(source)
    report=dict(schema="heptatorch.portable3324.complete-checkout-source.r133.v1",status="PASS_COMPLETE_CHECKOUT_SOURCE",
                source=pin(source),functions=3324,whole_parent_inverse=True,
                source_from_complete_checkout_only=True,historical_aggregate_input_paths_used=False,
                all_original633_inputs_unchanged=True,all_original671_inputs_unchanged=True,all_complete_inputs_unchanged=True,
                original_source_reports=reports,processes=stages,inputs_lock=pin(lock_raw),
                complete_source_inputs=len(lock["files"]),all3324_function_SSA_checked=True,
                whole_paired_controller_inverse=True,whole_partition_inverse=True,
                derived_builder=dr["derived_builder"],owners=dr["owners"],units=dr["variants"]["base"]["dense_units"],
                native_executed=False,Torch_executed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    save(a.output/"source-admission.json",report)
    print(json.dumps({k:report[k] for k in ("status","source","functions","units")}),flush=True)
if __name__=="__main__":main()
