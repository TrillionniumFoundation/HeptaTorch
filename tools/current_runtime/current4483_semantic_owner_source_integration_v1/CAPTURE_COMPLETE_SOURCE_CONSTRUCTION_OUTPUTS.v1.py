#!/usr/bin/env python3
"""Preserve every actual output after the single bounded source-construction component unit."""
import argparse,hashlib,json,os,stat,subprocess,sys
from pathlib import Path
def need(x,m):
    if not x:raise AssertionError(m)
def fields(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def whole(path):
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
    try:
        before=os.fstat(fd);need(stat.S_ISREG(before.st_mode),"regular complete original")
        h=hashlib.sha256();n=0;pieces=[]
        while True:
            b=os.read(fd,65536)
            if not b:break
            n+=len(b);h.update(b);pieces.append(b)
        after=os.fstat(fd);need(fields(before)==fields(after)==fields(os.lstat(path))and n==before.st_size,"whole EOF and unchanged nine fields")
        return b"".join(pieces),{"bytes":n,"sha256":h.hexdigest(),"nine_fields":fields(after),"whole_EOF":True}
    finally:os.close(fd)
def write(path,raw):
    with path.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
    got,row=whole(path);need(got==raw,"complete capture write/readback");return row

FIXED_CONTROLLER={"bytes":21861,"sha256":"737bf07b2913ca201b8294777ee617dea58b26e9c29710ea30eb5c3b1f2776c3"}
def bind_actual_roles(root,unit,request,wait,stdout,stderr,summary,report_row,environ):
    run=environ["GITHUB_RUN_ID"];attempt=environ["GITHUB_RUN_ATTEMPT"];head=environ["GITHUB_SHA"];repo=environ["GITHUB_WORKSPACE"]
    need(run.isdigit()and attempt=="1"and unit=="heptatorch-current4483-semantic-owner-source-"+run+"-"+attempt+".service","exact current CI invocation role")
    controller=repo+"/tools/current_runtime/current4483_semantic_owner_source_integration_v1/RUN_CURRENT4483_SEMANTIC_OWNER_SOURCE_ACTIONS.v1.py"
    expected_argv=["/usr/bin/python3","-I","-S","-B",controller,"--repo",repo,"--output",str(root/"actual"),"--head",head,"--unit",unit,"--self-bytes",str(FIXED_CONTROLLER["bytes"]),"--self-sha256",FIXED_CONTROLLER["sha256"]]
    need(request["schema"]=="heptatorch.current4483.semantic-owner-source.single-unit-request.v1"and request["unit"]==unit and request["run_id"]==run and request["attempt"]==attempt and request["head"]==head,"complete original request identity")
    need(request["controller"]=={"path":controller,**FIXED_CONTROLLER}and request["argv"]==expected_argv,"complete original controller and argv role")
    for k,v in {"CPU_seconds":60,"wall_seconds":90,"address_space_bytes":2147483648,"aggregate_memory_bytes":2147483648}.items():need(type(request[k])is int and request[k]==v,"unchanged original request budget "+k)
    for k in("strict_bridge_admission","current64_admission","Core_gate_grant_issued","native_executed"):need(request[k]is False,"original request no transferred claim "+k)
    need(request["full_SOURCE_admission"]is None,"original request full SOURCE scope")
    need(wait["schema"]=="heptatorch.current4483.semantic-owner-source.actual-unit-wait.v1"and wait["unit"]==unit and type(wait["exit_code"])is int and wait["exit_code"]==0,"actual same unit successful wait")
    for k in("wait_returned","stdout_EOF_after_wait","stderr_EOF_after_wait"):need(wait[k]is True,"actual wait and stream EOF "+k)
    need(wait["retry_started"]is False and wait["full_SOURCE_admission"]is None and wait["native_executed"]is False,"actual wait no retry or qualification")
    need(stderr==b"","complete successful unit stderr empty")
    message=json.loads(stdout)
    need(summary["status"]=="PASS_FRESH_ACTIONS_CURRENT4483_SEMANTIC_OWNER_SOURCE_COMPONENT"and summary["unit"]==unit and summary["run_id"]==run and summary["attempt"]==attempt and summary["head"]==head and summary["controller"]==FIXED_CONTROLLER,"complete actual report invocation/controller")
    need(summary["component_main_executed_once"]is True and summary["full_SOURCE_admission"]is None and summary["Core_gate_grant_issued"]is False and summary["runtime_qualified"]is False,"actual source-construction-only report scope")
    need(message["status"]==summary["status"]and message["report"]=={"path":str(root/"actual/REPORT.json"),**report_row}and message["full_SOURCE_admission"]is None and message["runtime_qualified"]is False,"whole unit stdout joins exact final report bytes and all nine fields")
    return {"request_identity_and_complete_argv":True,"wait_returned_and_both_EOF":True,"whole_stdout_report_pin_and_nine_fields_equal":True,"whole_stderr_empty":True}
def observe_original_cgroup_cleanup(cg,retired,lstat_fn=os.lstat,read_fn=None):
    need(cg.startswith("/")and".."not in Path(cg).parts,"original actual cgroup role")
    path=Path("/sys/fs/cgroup")/cg.lstrip("/")
    if read_fn is None:read_fn=lambda p:p.read_text()
    def absent(after_missing_control):
        return {"kind":"original_cgroup_observed_absent_after_successful_wait","path":cg,"manager_retired":retired,"explicit_directory_lstat_not_found":True,"confirmed_again_after_missing_control":after_missing_control}
    try:
        directory=lstat_fn(path)
    except FileNotFoundError:return absent(False)
    need(stat.S_ISDIR(directory.st_mode),"actual original cgroup directory")
    try:procs=read_fn(path/"cgroup.procs");events=read_fn(path/"cgroup.events")
    except FileNotFoundError:
        try:lstat_fn(path)
        except FileNotFoundError:return absent(True)
        raise AssertionError("original cgroup directory remains present with missing control file")
    need(not procs.strip()and dict(x.split()for x in events.splitlines()).get("populated")=="0","original cgroup has no remaining descendants")
    need(not retired,"retired manager requires observed original directory absence")
    return {"kind":"original_cgroup_observed_empty","path":cg,"cgroup.procs":procs,"cgroup.events":events,"manager_retired":False,"explicit_directory_lstat_not_found":False}

def main():
    p=argparse.ArgumentParser();p.add_argument("--root",type=Path,required=True);p.add_argument("--unit",required=True);q=p.parse_args()
    need(q.root.is_absolute()and str(q.root)==os.path.normpath(str(q.root))and q.root.is_dir()and not q.root.is_symlink(),"exact generation root")
    selfraw,selfpin=whole(Path(__file__).absolute());write(q.root/"EXECUTED_COMPLETE_CAPTURE.py",selfraw)
    props=["LoadState","ActiveState","SubState","Result","MainPID","ExecMainPID","ExecMainCode","ExecMainStatus","InvocationID","ControlGroup","MemoryMax","MemoryPeak","RuntimeMaxUSec","LimitCPU","LimitAS","KillMode"]
    values={};manager_error=None;manager_exit=None
    try:
        done=subprocess.run(["/usr/bin/systemctl","show",q.unit,"--no-pager","--property="+",".join(props)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=5,check=False)
        write(q.root/"POST_UNIT_MANAGER.stdout",done.stdout);write(q.root/"POST_UNIT_MANAGER.stderr",done.stderr)
        manager_exit=done.returncode;values=dict(x.split("=",1)for x in done.stdout.decode().splitlines()if"="in x)
        need((done.returncode==0 and done.stderr==b""and set(values)==set(props))or(done.returncode in(0,1)and values.get("LoadState")=="not-found"),"complete terminal manager or explicit retired unit observation")
    except BaseException as exc:manager_error=repr(exc)
    status="CAPTURED_FAILURE_OR_INCOMPLETE_COMPONENT";reason=None;wait=None;requestpin=None;waitpin=None;cleanup=None;role_binding=None;unit_stdout_pin=None;unit_stderr_pin=None

    try:
        request_raw,requestpin=whole(q.root/"UNIT_REQUEST.json");request=json.loads(request_raw)
        waitraw,waitpin=whole(q.root/"UNIT_WAIT.json");wait=json.loads(waitraw)
        unit_stdout,unit_stdout_pin=whole(q.root/"UNIT.stdout")
        unit_stderr,unit_stderr_pin=whole(q.root/"UNIT.stderr")
        need(manager_error is None,"terminal manager readback")
        raw,row=whole(q.root/"actual/REPORT.json");summary=json.loads(raw)
        role_binding=bind_actual_roles(q.root,q.unit,request,wait,unit_stdout,unit_stderr,summary,row,os.environ)
        retired=values.get("LoadState")=="not-found"
        if not retired:need(values["LoadState"]=="loaded"and values["ActiveState"]=="inactive"and values["SubState"]=="dead"and values["Result"]=="success"and values["MainPID"]=="0"and values["ExecMainCode"]=="1"and values["ExecMainStatus"]=="0","successful retained terminal unit")
        invocation=summary["actual_cgroup_observations"][0]["properties"]["InvocationID"]
        need(all(x["unit"]==q.unit and x["properties"]["InvocationID"]==invocation for x in summary["actual_cgroup_observations"]),"same actual live invocation observations")
        if not retired:need(values["InvocationID"]==invocation,"retained terminal manager belongs to the same invocation")
        cleanup=observe_original_cgroup_cleanup(summary["actual_cgroup_observations"][-1]["path"],retired)
        status="CAPTURED_COMPLETE_SUCCESSFUL_SEMANTIC_OWNER_SOURCE_COMPONENT"
    except BaseException as exc:reason=repr(exc)
    capture={"schema":"heptatorch.current4483.semantic-owner-source.complete-terminal-capture.v1","status":status,"reason":reason,"unit":q.unit,"manager_exit_code":manager_exit,"manager_error":manager_error,"manager_properties":values,"actual_original_cgroup_cleanup":cleanup,"complete_role_binding":role_binding,"unit_stdout_pin":unit_stdout_pin,"unit_stderr_pin":unit_stderr_pin,"wait":wait,"request_pin":requestpin,"wait_pin":waitpin,"capture_controller":selfpin,"unit_stdout_EOF_after_wait":isinstance(wait,dict)and wait.get("unit")==q.unit and wait.get("wait_returned")is True and wait.get("stdout_EOF_after_wait")is True,"unit_stderr_EOF_after_wait":isinstance(wait,dict)and wait.get("unit")==q.unit and wait.get("wait_returned")is True and wait.get("stderr_EOF_after_wait")is True,"original_construction_result_rewritten":False,"full_SOURCE_admission":None,"Core_gate_grant_issued":False,"native_executed":False,"runtime_qualified":False}
    write(q.root/"TERMINAL_CAPTURE.json",(json.dumps(capture,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
    rows=[]
    for path in sorted(q.root.rglob("*")):
        need(not path.is_symlink(),"no artifact symlink")
        if path.is_file():
            body,row=whole(path);rows.append({"name":str(path.relative_to(q.root)),**row});del body
        else:need(path.is_dir(),"no special artifact object")
    inventory={"schema":"heptatorch.current4483.semantic-owner-source.complete-output-inventory.v1","capture_status":status,"file_count":len(rows),"total_bytes":sum(x["bytes"]for x in rows),"files":rows,"inventory_self_excluded_to_avoid_circular_hash":True,"all_files_complete_EOF_and_SHA256":True,"failed_or_partial_construction_files_are_preserved_without_pass_claim":True,"full_SOURCE_admission":None,"runtime_qualified":False}
    result=write(q.root/"COMPLETE_OUTPUT_INVENTORY.json",(json.dumps(inventory,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
    print(json.dumps({"status":status,"inventory":result,"files":len(rows),"bytes":inventory["total_bytes"],"full_SOURCE_admission":None},sort_keys=True))
    return 0 if status=="CAPTURED_COMPLETE_SUCCESSFUL_SEMANTIC_OWNER_SOURCE_COMPONENT"else 1
if __name__=="__main__":raise SystemExit(main())
