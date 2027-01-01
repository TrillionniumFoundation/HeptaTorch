#!/usr/bin/env python3
"""One execution per remaining fixed case; two independent bounded workers, no retry."""
import argparse,concurrent.futures,gzip,hashlib,json,os,subprocess,time,stat
from pathlib import Path
def need(x,m):
    if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,w):
    s=p.stat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),"regular fixed input");raw=p.read_bytes();t=p.stat();need((s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns),"stable full input")
    h=pin(raw)
    for k,v in w.items():need(h[k]==v,"fixed input "+str(p)+" "+k)
    return raw
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--root",type=Path,required=True);ap.add_argument("--vm",type=Path,required=True);a=ap.parse_args();b=a.root
    batch=b/"actual-materialized-components-v1/batch-remaining41-v1";batch.mkdir(parents=True,exist_ok=False);start=time.monotonic()
    controller=b/"controls/CHECK_MATERIALIZED_COMPONENT.v2.py";runner=b/"controls/RUN_BOUNDED.py";plan_path=b/"controls/MATERIALIZED_COMPONENT42_PLAN.v1.json"
    fixed=[(controller,dict(git_blob_sha="152ee075be3d3e6c51cc708b3d08610e199cb907")),(runner,dict(git_blob_sha="c0216b806d45d21cfbbaa60db262eb2e7bf78d45")),(plan_path,dict(git_blob_sha="1a67aadee281357d480b5398cee8e603773dbc7e"))]
    raws=[read(p,w)for p,w in fixed];plan=json.loads(raws[2]);need(plan["order"]==[1,0,*range(2,42)]and plan["retry"]is False,"frozen exact41 remainder")
    first=b/"actual-materialized-components-v1/case-01"
    first_report=json.loads(read(first/"result/REPORT.json",dict(git_blob_sha="92b71259a976a8f1ae47159fa1b0de5051ebc2b6")))
    first_terminal=json.loads(read(first/"TERMINAL.json",dict(git_blob_sha="14ee0ddc79a240cdab8d1e34c9022ad02576f913")))
    need(first_report["status"].startswith("PASS_")and first_terminal["original_resource_gate_pass"]is True and first_terminal["exit_code"]==0,"already completed first case, never restart")
    order=plan["order"][1:];need(all(not(b/("actual-materialized-components-v1/case-%02d"%i)).exists()for i in order),"all new identities absent")
    report=dict(schema="heptatorch.materialized-source-component.remaining41-batch.v1",status="RUNNING",maximum_parallel=2,per_case_original_limits=plan["per_case"],original_case01_reexecuted=False,retry=False,aggregate_resource_qualification=False,rows=[])
    def work(i):
        out=b/("actual-materialized-components-v1/case-%02d"%i);cmd=["python3","-I","-B",str(runner),"--output",str(out),"--cpu","90","--wall","120","--outer","150","--memory","2147483648","--","python3","-I","-B",str(controller),"--package",str(b/"actual-materialized-package-v9/source/package"),"--admission",str(b/"actual-materialized-package-readonly-v1/result/REPORT.json"),"--vm",str(a.vm),"--reference",str(b/"actual-materialized-reference-v1/result/REPORT.json"),"--cases",str(b/"public-plan-v1/PREDECLARED_CASES.json"),"--reference-index",str(i),"--output",str(out/"result")]
        p=subprocess.Popen(cmd,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE);stdout,stderr=p.communicate()
        (batch/("case-%02d.runner.stdout"%i)).write_bytes(stdout);(batch/("case-%02d.runner.stderr"%i)).write_bytes(stderr)
        row=dict(reference_index=i,runner_pid=p.pid,runner_exit_code=p.returncode,runner_reaped=True,runner_stdout_EOF=True,runner_stderr_EOF=True,runner_stdout=pin(stdout),runner_stderr=pin(stderr))
        terminal_path=out/"TERMINAL.json";result_path=out/"result/REPORT.json"
        if terminal_path.exists():raw=terminal_path.read_bytes();row["terminal"]=pin(raw);row["actual_terminal"]=json.loads(raw)
        if result_path.exists():raw=result_path.read_bytes();row["report"]=pin(raw);value=json.loads(raw);row["actual_status"]=value["status"];row["steps"]=value.get("steps");row["failure"]=value.get("failure")
        census=[]
        for path in sorted(out.rglob("*")):
            if not path.is_file():continue
            raw=path.read_bytes();entry=dict(path=path.relative_to(out).as_posix(),content=pin(raw))
            if path.suffix==".gz":entry["full_gzip_decoded"]=pin(gzip.decompress(raw))
            census.append(entry)
        row["whole_file_census"]=census;(batch/("case-%02d.COMPLETE_READBACK.json"%i)).write_bytes(enc(row))
        return row
    with concurrent.futures.ThreadPoolExecutor(max_workers=2)as pool:
        futures={pool.submit(work,i):i for i in order}
        for future in concurrent.futures.as_completed(futures):
            i=futures[future]
            try:row=future.result()
            except BaseException as e:row=dict(reference_index=i,batch_exception=dict(type=type(e).__name__,message=str(e)),retry=False)
            report["rows"].append(row);print(json.dumps({k:row.get(k)for k in("reference_index","runner_exit_code","actual_status","steps","batch_exception")}),flush=True)
            (batch/"PROGRESS.json").write_bytes(enc(report))
    need(all(read(p,w)==raw for(p,w),raw in zip(fixed,raws)),"whole control final re-read")
    report["rows"].sort(key=lambda x:x["reference_index"]);report["elapsed_seconds"]=time.monotonic()-start
    report["status"]="PASS_ALL41_REMAINING_INDEPENDENT_COMPONENTS"if all(x.get("runner_exit_code")==0 and x.get("actual_status","").startswith("PASS_")and x.get("actual_terminal",{}).get("original_resource_gate_pass")is True for x in report["rows"])else"FAIL_COMPLETE_REMAINING41_BATCH"
    raw=enc(report);(batch/"REPORT.json").write_bytes(raw);print(json.dumps(dict(status=report["status"],rows=len(report["rows"]),report=pin(raw))),flush=True)
    return 0 if report["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
