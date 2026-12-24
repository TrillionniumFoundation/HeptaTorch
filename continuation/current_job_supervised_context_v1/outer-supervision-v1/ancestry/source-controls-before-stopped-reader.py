#!/usr/bin/env python3
"""Execute real isolated SOURCE process, separate-session and full cleanup controls."""
import argparse
import ast
import concurrent.futures
import hashlib
import json
import os
from pathlib import Path
import signal
import stat
import sys
import threading
import time
import traceback
import types

PREFIX = "continuation/current_job_supervised_context_v1/outer-supervision-v1/"
SELF_PATH = PREFIX + "source_controls.py"
INPUT_PATH = PREFIX + "source-input.json"
OUTER = json.loads("{\"path\":\"continuation/current_job_supervised_context_v1/outer-supervision-v1/outer_supervision.py\",\"blob_sha\":\"99399d5dee45eb1ad3a43d809a8276797077c43b\",\"bytes\":13003,\"sha256\":\"c8ebafd67335f323c963089ff53aa1805033b3395959ecded339a7cd55724df6\"}")
FIXTURE = json.loads("{\"path\":\"continuation/current_job_supervised_context_v1/outer-supervision-v1/process_fixture.py\",\"blob_sha\":\"09be6f20792732f04a1481f24ce778df90f2a00e\",\"bytes\":12477,\"sha256\":\"bc4387d9192225f079e184ddbdaf518805a6ea8c01f64c6ab8f002c046447242\"}")
FIELDS = ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")
SCHEMA = "heptatorch.current-outer-supervision.actual-source.v1"
STATUS = "PASS_ACTUAL_OUTER_PROCESS_TREE_SOURCE_ONLY"
CONTROL_NAMES = [
    "production-source600-complete-inner-base3",
    "production-collector2040-complete-inner-base3",
    "nonzero-parent-retains-two-complete-streams",
    "stdout-eof-before-stderr",
    "stderr-eof-before-stdout",
    "short-timeout-cleans-original-new-session-child",
    "early-parent-exit-cleans-original-new-session-child",
    "wrong-starttime-refuses-signal-before-owned-cleanup",
    "bounded-two-independent-owners-keep-success-and-failure",
    "base3-child-refuses-parent-context-without-mutation",
    "exact-production-deadline-type-and-value-refusals",
    "explicit-mirror-type-refusals-before-spawn",
    "source-owned-whole-lineage-and-closed-environment",
]


def need(ok,message):
    if not ok:
        raise ValueError("complete outer SOURCE controls: "+message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest(),
                bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def decode(raw):
    def pairs(rows):
        out={}
        for key,value in rows:
            need(key not in out,"duplicate complete JSON key")
            out[key]=value
        return out
    return json.loads(raw,object_pairs_hook=pairs,
        parse_constant=lambda value: (_ for _ in ()).throw(ValueError("nonfinite complete JSON")))


def exact_value(left,right):
    if type(left) is not type(right):
        return False
    if type(left) is dict:
        return set(left)==set(right) and all(exact_value(left[k],right[k]) for k in left)
    if type(left) is list:
        return len(left)==len(right) and all(exact_value(a,b) for a,b in zip(left,right))
    return left==right


def checked_pin(pin):
    need(type(pin) is dict and set(pin)=={"path","blob_sha","bytes","sha256"}
         and type(pin["path"]) is str and type(pin["bytes"]) is int and pin["bytes"]>0,
         "closed complete nonempty source pin")
    rel=Path(pin["path"])
    need(not rel.is_absolute() and rel.as_posix()==pin["path"] and ".." not in rel.parts
         and all(type(pin[name]) is str and len(pin[name])==size
                 and all(c in "0123456789abcdef" for c in pin[name])
                 for name,size in (("blob_sha",40),("sha256",64))),"exact full source identities")
    return pin


def whole(path,expected=None,maximum=16777216):
    path=Path(path)
    need(path.is_absolute() and path.resolve(strict=True)==path and not path.is_symlink(),
         "canonical complete input/output")
    first=path.lstat()
    facts={key:getattr(first,key) for key in FIELDS}
    need(stat.S_ISREG(first.st_mode) and first.st_nlink==1 and 0<=first.st_size<=maximum,
         "ordinary complete bounded source/control file")
    with path.open("rb") as stream:
        need({key:getattr(os.fstat(stream.fileno()),key) for key in FIELDS}==facts,"same opened file")
        raw=stream.read(first.st_size+1)
        need(len(raw)==first.st_size and stream.read(1)==b""
             and {key:getattr(os.fstat(stream.fileno()),key) for key in FIELDS}==facts,
             "complete stable file through EOF")
    need({key:getattr(path.lstat(),key) for key in FIELDS}==facts,"same complete path after read")
    full=identity(raw)
    if expected is not None:
        need(full=={key:expected[key] for key in full},"every source identity byte")
    return raw,dict(path=str(path),identity=full,stat=facts)


def save(path,value):
    raw=(json.dumps(value,sort_keys=True,indent=2,ensure_ascii=True,allow_nan=False)+"\n").encode()
    need(len(raw)<=16777216,"complete SOURCE output stays within original16MiB member bound")
    with Path(path).open("xb") as stream:
        need(stream.write(raw)==len(raw),"whole SOURCE control record write")
        stream.flush()
        os.fsync(stream.fileno())
    saved,fact=whole(path)
    need(saved==raw and exact_value(decode(saved),value),"strict whole JSON-native SOURCE report readback")
    return fact


def load_module(root,pin,name):
    raw,fact=whole(root/pin["path"],pin)
    value=types.ModuleType(name)
    value.__file__=str(root/pin["path"])
    exec(compile(raw,value.__file__,"exec",dont_inherit=True,optimize=0),value.__dict__)
    need(whole(root/pin["path"],pin)==(raw,fact),"whole executable program stays unchanged")
    return value


def error_value(error):
    return dict(type=type(error).__name__,message=str(error),
                complete_traceback="".join(traceback.format_exception(error)),
                notes=list(getattr(error,"__notes__",[])))


def source_scope():
    return dict(actual_CPython=True,actual_file_IO=True,actual_native=False,actual_Torch=False,
        actual_HIA_compiler=False,Runtime_constructed=False,Tensor_constructed=False,
        Owner_constructed=False,numerical_qualification=False,full_PyTorch_qualification=False)


def command_for(root,directory,action):
    return [str(Path(sys.executable).resolve(strict=True)),"-I","-S","-B",
        str(root/FIXTURE["path"]),"parent","--repository",str(root),
        "--output",str(directory/"fixture"),"--action",action]


def stopped_rows(S,receipt):
    rows=[]
    remaining=[]
    for before in receipt["tracked_processes"]:
        pid=before["pid"]
        need(type(pid) is type(before["start_ticks"]) is int and pid>0 and before["start_ticks"]>0,
             "complete actual original PID and incarnation")
        try:
            after=S.process_row(pid)
        except (FileNotFoundError,ProcessLookupError):
            rows.append(dict(original=before,after=None,original_incarnation_stopped=True,
                             disposition="absent"))
            continue
        same=after["start_ticks"]==before["start_ticks"]
        stopped=not same or after["state"] in ("Z","X")
        rows.append(dict(original=before,after=after,original_incarnation_stopped=stopped,
            disposition="reused-unrelated-incarnation" if not same else
                        "stopped-zombie-or-dead" if stopped else "unexpected-still-running"))
        if not stopped:
            remaining.append((pid,after))
    if remaining:
        # This is a failing control. Cleanup may use only the already observed
        # exact owned incarnations; it never turns the failed check into PASS.
        cleanup=[]
        for pid,row in remaining:
            tree=S.ProcessTree(pid)
            need(tree.known.get(pid,{}).get("start_ticks")==row["start_ticks"],
                 "same observed owned incarnation before emergency SOURCE cleanup")
            sent=tree.signal_exact(pid,row,signal.SIGKILL)
            cleanup.append(dict(pid=pid,start_ticks=row["start_ticks"],signal_sent=sent))
        raise ValueError("owned SOURCE processes remained after original cleanup: "+json.dumps(
            dict(observed=rows,emergency_cleanup=cleanup),sort_keys=True))
    return rows


def process_binding(value,argv,cwd,pid,ppid,environment):
    process=value["process"]
    need(type(process["pid"]) is type(process["ppid"]) is type(process["start_ticks"]) is int
         and process["pid"]==pid and process["ppid"]==ppid and process["start_ticks"]>0
         and process["process_group"]==process["session"]==pid
         and process["argv"]==argv and process["cwd"]==str(cwd)
         and process["executable"]==str(Path(argv[0]).resolve(strict=True))
         and process["implementation"]=="cpython" and process["version"]==[3,12]
         and process["flags"]==dict(isolated=1,no_site=1,no_user_site=1,ignore_environment=1,
                                    dont_write_bytecode=1,optimize=0)
         and exact_value(value["environment"],environment),
         "real exact isolated process, full argv, clean selected environment and new session")
    return process


def inspect_actual(S,root,case,command,receipt,selected,expected_exit,expected_timeout,expected_cleanup):
    runner=case/"runner"
    raw,runner_fact=whole(runner/"runner.json")
    saved=decode(raw)
    need(exact_value(saved,receipt),"whole original outer receipt read back unchanged")
    streams={}
    raw_streams={}
    for name in ("stdout","stderr"):
        data,fact=whole(runner/("runner."+name))
        need(type(saved[name+"_bytes"]) is int and saved[name+"_bytes"]==len(data)
             and saved[name+"_sha256"]==identity(data)["sha256"],"entire exact original stream "+name)
        streams[name]=fact
        raw_streams[name]=data
    need(saved["argv"]==command and saved["started"] is True
         and saved["exit_code"]==expected_exit
         and saved["stdout_EOF"] is saved["stderr_EOF"] is True
         and saved["stderr_mirrored"] is False
         and saved.get("timed_out",False) is expected_timeout
         and saved["forced_cleanup"] is expected_cleanup
         and "execution_error" not in saved
         and saved["cleanup_errors"]==saved["running_descendants_after_cleanup"]==[]
         and saved["termination_method"]=="exact-PID-starttime-and-pidfd-signals",
         "original full stop/exit/EOF/cleanup contract, including intended failed commands")
    after=stopped_rows(S,saved)
    parent_raw,parent_fact=whole(case/"fixture/start.json")
    parent=decode(parent_raw)
    parent_process=process_binding(parent,command,root,saved["pid"],os.getpid(),selected)
    child_raw,child_fact=whole(case/"fixture/inner/start.json")
    child=decode(child_raw)
    inner_cmd_raw,inner_cmd_fact=whole(case/"fixture/inner-command.json")
    inner_command=decode(inner_cmd_raw)
    need(inner_command["timeout_seconds"]==600
         and inner_command["original_inner_environment"]==dict(PATH=os.defpath,LANG="C.UTF-8",LC_ALL="C.UTF-8"),
         "the original inner deadline and exactly BASE3 stay unchanged")
    child_process=process_binding(child,inner_command["argv"],root,child["process"]["pid"],
        parent_process["pid"],inner_command["original_inner_environment"])
    need(child_process["pid"]!=parent_process["pid"] and child_process["session"]!=parent_process["session"],
         "actual inner child is a separate session, not the outer group")
    need(len(saved["tracked_processes"])==2
         and {row["pid"] for row in saved["tracked_processes"]}=={parent_process["pid"],child_process["pid"]},
         "outer supervisor tracked both exact independent sessions")
    for process in (parent_process,child_process):
        tracked=[row for row in saved["tracked_processes"] if row["pid"]==process["pid"]]
        need(len(tracked)==1 and tracked[0]["start_ticks"]==process["start_ticks"]
             and tracked[0]["ppid"]==process["ppid"] and tracked[0]["session"]==process["session"]
             and tracked[0]["process_group"]==process["process_group"],"same actually tracked process incarnation")
    need(set(saved["terminated_process_groups"]).issubset(
             {row["process_group"] for row in saved["tracked_processes"]})
         and bool(saved["terminated_process_groups"]) is expected_cleanup,
         "every termination names an observed owned process group")
    details=dict(original_supervisor=saved,complete_original_receipt=runner_fact,
        complete_stdout=streams["stdout"],complete_stderr=streams["stderr"],
        complete_parent_start=dict(fact=parent_fact,value=parent),
        complete_inner_start=dict(fact=child_fact,value=child),
        complete_inner_command=dict(fact=inner_cmd_fact,value=inner_command),
        complete_stopped_process_readback=after)
    return details,raw_streams


def exercise(S,root,scope,name,action,seconds,production,selected,
             expected_exit=0,expected_timeout=False,expected_cleanup=False):
    case=scope/name
    case.mkdir()
    command=command_for(root,case,action)
    result=dict(name=name,status="ENTERED",action=action,command=command,timeout_seconds=seconds,
        production_API_used=production,original_inner_timeout_seconds=600,
        monotonic_started_ns=time.monotonic_ns(),complete_retention_errors=[],**source_scope())
    primary=None
    receipt=None
    try:
        if production:
            receipt=S.supervise_parent(command,case/"runner",seconds,cwd=root)
        else:
            (case/"runner").mkdir()
            receipt=S.execute(command,case/"runner",seconds,cwd=str(root),
                              mirror_stderr=False,mirror_stdout=False)
        need(receipt["timeout_seconds"]==seconds,"exact selected actual SOURCE or production deadline")
        details,streams=inspect_actual(S,root,case,command,receipt,selected,expected_exit,
                                      expected_timeout,expected_cleanup)
        result.update(details)
        if action not in ("timeout-session","parent-exit"):
            raw,fact=whole(case/"fixture/result.json")
            parent=decode(raw)
            iraw,ifact=whole(case/"fixture/inner/result.json")
            child=decode(iraw)
            original_raw,original_fact=whole(case/"fixture/inner-runner/runner.json")
            original=decode(original_raw)
            need(parent["status"]=="PASS_ACTUAL_PARENT_SOURCE_FIXTURE"
                 and child["status"]=="PASS_ACTUAL_INNER_SOURCE_FIXTURE"
                 and exact_value(parent["complete_inner_supervisor"],original)
                 and parent["intended_exit_code"]==expected_exit
                 and original["argv"]==details["complete_inner_command"]["value"]["argv"]
                 and original["pid"]==details["complete_inner_start"]["value"]["process"]["pid"]
                 and original["timeout_seconds"]==600 and original["exit_code"]==0
                 and original["stdout_EOF"] is original["stderr_EOF"] is True
                 and original["forced_cleanup"] is False
                 and original["cleanup_errors"]==original["running_descendants_after_cleanup"]
                    ==original["terminated_process_groups"]==[],
                 "complete unchanged original inner supervisor and both actual fixture reports")
            inner_streams={}
            for stream,expected in (("stdout",b"INNER_READY\nINNER_STDOUT\n"),("stderr",b"INNER_STDERR\n")):
                data,sfact=whole(case/("fixture/inner-runner/runner."+stream))
                need(data==expected and original[stream+"_bytes"]==len(data)
                     and original[stream+"_sha256"]==identity(data)["sha256"],
                     "every original inner stdout/stderr byte")
                inner_streams[stream]=sfact
            stdout=b"INNER_READY\nINNER_STDOUT\nPARENT_STDOUT\n"
            stderr=b"PARENT_STDERR\n"
            if action=="stdout-first":
                stderr+=b"PARENT_STDERR_AFTER_STDOUT_EOF\n"
                need([row["event"] for row in parent["stream_events"]]==[
                    "stdout-close","stderr-after-stdout-close"],"stdout EOF comes before later stderr")
            elif action=="stderr-first":
                stdout+=b"PARENT_STDOUT_AFTER_STDERR_EOF\n"
                need([row["event"] for row in parent["stream_events"]]==[
                    "stderr-close","stdout-after-stderr-close"],"stderr EOF comes before later stdout")
            else:
                need(parent["stream_events"]==[],"no undeclared stream transition")
            if parent["stream_events"]:
                need(all(type(row["monotonic_ns"]) is int for row in parent["stream_events"])
                     and parent["stream_events"][1]["monotonic_ns"]>parent["stream_events"][0]["monotonic_ns"],
                     "actual ordered stream-close event instants")
            need(streams==dict(stdout=stdout,stderr=stderr),"both complete outer streams exactly retain all source bytes")
            if action=="missing-context":
                need(child["complete_expected_refusal"]==dict(type="ValueError",
                    message="missing actual public SOURCE parent context"),
                    "actual unchanged BASE3 child cannot become an outer public-context producer")
            else:
                need(child["complete_expected_refusal"] is None,"no unexpected fixture refusal")
            result.update(complete_parent_result=dict(fact=fact,value=parent),
                complete_inner_result=dict(fact=ifact,value=child),
                complete_original_inner_receipt=dict(fact=original_fact,value=original),
                complete_original_inner_streams=inner_streams)
        elif action=="timeout-session":
            need(streams==dict(stdout=b"INNER_READY\n",stderr=b""),"entire timeout streams retained without fabricated completion")
            need(not (case/"fixture/result.json").exists()
                 and not (case/"fixture/inner/result.json").exists(),"killed fixtures were not reclassified as completed")
        else:
            raw,fact=whole(case/"fixture/planned-parent-exit.json")
            plan=decode(raw)
            need(plan["original_supervisor_thread_alive"] is True and plan["intended_exit_code"]==23
                 and exact_value(plan["inner"],details["complete_inner_start"]["value"])
                 and streams==dict(stdout=b"INNER_READY\n"+b"PARENT_TRACKING_WINDOW\n"*20,stderr=b""),
                 "real original-supervisor descendant remained when its producer deliberately exited")
            result["complete_planned_parent_exit"]=dict(fact=fact,value=plan)
        need(S.source_parent_environment()==selected,"actual selected source parent environment unchanged")
        result["status"]="PASS"
    except BaseException as error:
        primary=error
        result["status"]="FAIL"
        result["complete_primary"]=error_value(error)
        if receipt is not None:
            result["complete_original_receipt_return"]=receipt
        for name2 in ("runner.json","runner.stdout","runner.stderr"):
            path=case/"runner"/name2
            try:
                if path.exists():
                    raw,fact=whole(path)
                    result.setdefault("complete_failure_files",{})[name2]=fact
                    if name2=="runner.json":
                        result["complete_failure_original_receipt"]=decode(raw)
            except BaseException as secondary:
                result["complete_retention_errors"].append(error_value(secondary))
    result["monotonic_stopped_ns"]=time.monotonic_ns()
    if result["monotonic_stopped_ns"]-result["monotonic_started_ns"]>=(seconds+30)*1000000000:
        late=ValueError("actual original cleanup and EOF exceeded the fixed additional thirty-second bound")
        if primary is None:
            primary=late
            result["status"]="FAIL"
            result["complete_primary"]=error_value(late)
        else:
            result["complete_retention_errors"].append(error_value(late))
    result["primary_present"]=primary is not None
    result["complete_control_result"]=save(case/"control-result.json",result)
    return result


def grouped_result(path,name,details,primary=None):
    value=dict(name=name,status="PASS" if primary is None else "FAIL",details=details,
        primary_present=primary is not None,complete_retention_errors=[],**source_scope())
    if primary is not None:
        value["complete_primary"]=error_value(primary)
    value["complete_control_result"]=save(path/"control-result.json",value)
    return value


def wrong_starttime_control(S,root,output,selected):
    name=CONTROL_NAMES[7]
    group=output/name
    group.mkdir()
    details={}
    primary=None
    actual=None
    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
        future=pool.submit(exercise,S,root,group,"actual","timeout-session",5,False,selected,-9,True,True)
        try:
            ready=group/"actual/fixture/inner/ready.flag"
            deadline=time.monotonic()+4.5
            while not ready.exists():
                need(time.monotonic()<deadline,"real child is ready before stale-incarnation SOURCE refusal")
                time.sleep(0.005)
            parent_raw,parent_fact=whole(group/"actual/fixture/start.json")
            parent=decode(parent_raw)["process"]
            current=S.process_row(parent["pid"])
            need(current["start_ticks"]==parent["start_ticks"]
                 and current["session"]==parent["pid"] and current["state"] not in ("Z","X","T"),
                 "actual owned running producer before guarded signal")
            guard=S.ProcessTree(parent["pid"])
            need(guard.known[parent["pid"]]["start_ticks"]==parent["start_ticks"],
                 "whole actual ownership before negative starttime control")
            wrong=dict(current,start_ticks=current["start_ticks"]+1)
            returned=guard.signal_exact(parent["pid"],wrong,signal.SIGSTOP)
            after=S.process_row(parent["pid"])
            need(returned is False and after["start_ticks"]==current["start_ticks"]
                 and after["state"] not in ("Z","X","T") and guard.cleanup_errors==[],
                 "pidfd-open plus exact starttime refuses a real stale-incarnation signal")
            details["complete_wrong_starttime_refusal"]=dict(
                complete_actual_parent_start=parent_fact,actual_before=current,
                intentionally_wrong_incarnation=wrong,signal=signal.SIGSTOP,
                signal_sent=returned,actual_after=after,
                no_foreign_or_reused_process_signalled=True)
            save(group/"wrong-starttime-refusal.json",details["complete_wrong_starttime_refusal"])
        except BaseException as error:
            primary=error
        finally:
            try:
                actual=future.result(timeout=35)
                details["complete_actual_timeout_control"]=actual
                need(actual["status"]=="PASS" and actual["primary_present"] is False,
                     "same owned actual invocation later completes original full timeout cleanup")
            except BaseException as error:
                if primary is None:
                    primary=error
                else:
                    primary.add_note("whole actual timeout cleanup also failed: "+repr(error))
    return grouped_result(group,name,details,primary)


def parallel_control(S,root,output,selected):
    name=CONTROL_NAMES[8]
    group=output/name
    group.mkdir()
    details={}
    primary=None
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        futures=[
            pool.submit(exercise,S,root,group,"success","normal-held",10,False,selected),
            pool.submit(exercise,S,root,group,"timeout","timeout-session",5,False,selected,-9,True,True)]
        children=[]
        for future in futures:
            try:
                children.append(future.result(timeout=40))
            except BaseException as error:
                if primary is None:
                    primary=error
                else:
                    primary.add_note("other independent outer owner also failed: "+repr(error))
        details["complete_independent_owners"]=children
    try:
        need(len(children)==2 and all(row["status"]=="PASS" for row in children),
             "one actual success and one actual timeout retain both complete original receipts")
        success,timeout=children
        p=success["complete_parent_start"]["value"]
        q=timeout["complete_parent_start"]["value"]
        end=success["complete_parent_result"]["value"]["monotonic_ns"]
        need(max(p["monotonic_ns"],q["monotonic_ns"])<end
             and timeout["monotonic_stopped_ns"]>end,
             "both actual producers overlap before the successful owner ends")
        first={row["pid"] for row in success["original_supervisor"]["tracked_processes"]}
        second={row["pid"] for row in timeout["original_supervisor"]["tracked_processes"]}
        need(first.isdisjoint(second) and len(first)==len(second)==2
             and success["original_supervisor"]["terminated_process_groups"]==[]
             and timeout["original_supervisor"]["terminated_process_groups"],
             "separate exact parent/inner ownership and failed-owner cleanup do not touch success")
        events=[
            dict(kind="start",pid=p["process"]["pid"],at=p["monotonic_ns"],delta=1),
            dict(kind="start",pid=q["process"]["pid"],at=q["monotonic_ns"],delta=1),
            dict(kind="stopped",pid=p["process"]["pid"],at=success["monotonic_stopped_ns"],delta=-1),
            dict(kind="stopped",pid=q["process"]["pid"],at=timeout["monotonic_stopped_ns"],delta=-1)]
        events.sort(key=lambda row:(row["at"],-row["delta"]))
        active=peak=0
        for row in events:
            active+=row["delta"]
            peak=max(peak,active)
            need(0<=active<=2,"two observed outer owner intervals never exceed the fixed bound")
        need(active==0 and peak==2,"both real SOURCE owners completed and actual peak is two")
        details.update(complete_observed_owner_intervals=events,actual_peak_outer_parents=peak,
            both_original_inner_supervisors_still_BASE3=True,
            original_inner_deadline_seconds=600,process_tree_ownership_crossed=False)
    except BaseException as error:
        if primary is None:
            primary=error
        else:
            primary.add_note("whole independent owner comparison also failed: "+repr(error))
    return grouped_result(group,name,details,primary)


def deadline_refusals(S,root,output):
    name=CONTROL_NAMES[10]
    group=output/name
    group.mkdir()
    cases=[]
    primary=None
    for ordinal,value in enumerate((True,600.0,2040.0,0,599,2041)):
        target=group/("not-created-"+str(ordinal))
        command=command_for(root,group,"normal")
        try:
            try:
                S.supervise_parent(command,target,value,cwd=root)
            except ValueError as error:
                need(str(error)=="exact outer SOURCE600 or collector2040 deadline",
                     "exact deadline/type gate before any subprocess")
                cases.append(dict(value=value,type=type(value).__name__,expected_refusal=error_value(error),
                    output_observed_absent=not target.exists() and not target.is_symlink(),
                    actual_process_started=False))
            else:
                raise ValueError("invalid outer deadline unexpectedly admitted")
            need(not target.exists() and not target.is_symlink(),"invalid deadline creates no output or process")
        except BaseException as error:
            if primary is None:
                primary=error
            else:
                primary.add_note("further complete deadline refusal failed: "+repr(error))
    need(len(cases)==6 or primary is not None,"all six deadline refusals retained")
    return grouped_result(group,name,dict(complete_refusals=cases,expected_refusal_count=6),primary)


def mirror_refusals(S,root,output):
    name=CONTROL_NAMES[11]
    group=output/name
    group.mkdir()
    rows=[]
    primary=None
    for role in ("stdout","stderr"):
        directory=group/role
        directory.mkdir()
        command=command_for(root,group,"normal")
        supplied=dict(mirror_stdout=False,mirror_stderr=False)
        supplied["mirror_"+role]=0
        caught=None
        try:
            try:
                S.execute(command,directory,10,cwd=str(root),**supplied)
            except TypeError as error:
                caught=error
                need(str(error)=="mirror_"+role+" must be an explicit bool",
                     "precise explicit mirror type refusal")
            else:
                raise ValueError("nonboolean mirror unexpectedly started a process")
            raw,fact=whole(directory/"runner.json")
            receipt=decode(raw)
            need(caught is not None and receipt["started"] is False and "pid" not in receipt
                 and receipt["stdout_EOF"] is receipt["stderr_EOF"] is False
                 and receipt["stdout_bytes"]==receipt["stderr_bytes"]==0
                 and receipt["stdout_sha256"]==receipt["stderr_sha256"]==identity(b"")["sha256"]
                 and receipt["execution_error"]==dict(type="TypeError",message=str(caught))
                 and not (directory/"runner.stdout").exists() and not (directory/"runner.stderr").exists(),
                 "entire original exception receipt proves refusal before process or stream creation")
            rows.append(dict(role=role,supplied=supplied,complete_exception=error_value(caught),
                complete_original_receipt=dict(fact=fact,value=receipt),actual_process_started=False))
        except BaseException as error:
            if primary is None:
                primary=error
            else:
                primary.add_note("other exact mirror refusal also failed: "+repr(error))
    return grouped_result(group,name,dict(complete_refusals=rows,expected_refusal_count=2),primary)


def full_regions(raw):
    text=raw.decode("utf-8")
    nodes=[node for node in ast.parse(text).body if isinstance(node,(ast.FunctionDef,ast.ClassDef))]
    lines=text.splitlines(keepends=True)
    result={}
    for ordinal,node in enumerate(nodes):
        stop=nodes[ordinal+1].lineno-1 if ordinal+1<len(nodes) else len(lines)
        result[node.name]="".join(lines[node.lineno-1:stop]).encode("utf-8")
    return result


def lineage_control(root,I,source_rows,derivation):
    before=source_rows["ancestor"]["raw"]
    after=source_rows["outer"]["raw"]
    need(derivation["before"]==I["programs"]["ancestor"] and derivation["after"]==OUTER
         and derivation["literal_count"]==len(derivation["literals"])==5
         and derivation["complete_forward_inverse"] is True,
         "one complete fixed outer derivation")
    current=before
    stages=[]
    for row in derivation["literals"]:
        old,new=row["before"].encode(),row["after"].encode()
        position=row["offset_in_current_before_bytes"]
        need(type(position) is int and current.count(old)==1 and current[position:position+len(old)]==old,
             "whole unique complete forward source literal")
        current=current[:position]+new+current[position+len(old):]
        stages.append(dict(role=row["role"],complete_identity_after=identity(current)))
    need(current==after,"entire actual outer module equals complete forward derivation")
    for row in reversed(derivation["literals"]):
        old,new=row["before"].encode(),row["after"].encode()
        position=row["offset_in_current_after_bytes"]
        need(current.count(new)==1 and current[position:position+len(new)]==new,
             "whole unique complete inverse source literal")
        current=current[:position]+old+current[position+len(new):]
    need(current==before,"entire ancestor recovered by all inverse replacements")
    old,new=full_regions(before),full_regions(after)
    preserved=[]
    for row in derivation["preserved_regions"]:
        name=row["name"]
        need(old[name]==new[name]==row["complete_source"].encode()
             and identity(old[name])==row["identity"],"whole unchanged owned-process helper "+name)
        preserved.append(dict(name=name,complete_identity=identity(old[name])))
    need([row["name"] for row in preserved]==[
        "process_row","process_table","ProcessTree","source_parent_environment"],
        "complete original ownership and actual-context helper population")
    compiler=[]
    for name,row in source_rows.items():
        compile(row["raw"],str(root/I["programs"][name]["path"]),"exec",dont_inherit=True,optimize=0)
        compiler.append(dict(role=name,source=I["programs"][name],complete_compile=True))
    need(len(compiler)==5,"five complete fixed Python source modules compiled")
    S=load_module(root,OUTER,"outer_source_full_shape")
    F=load_module(root,FIXTURE,"whole_actual_source_process_fixture")
    need(F.OUTER==OUTER and F.INNER==I["programs"]["inner"]
         and F.INNER==derivation["inner_supervisor_unchanged"]
         and F.SELF==FIXTURE["path"] and F.PUBLIC==S.PUBLIC_CONTEXT_FIELDS,
         "whole fixture constants bind the same outer and unchanged original inner supervisor")
    before_environment={key:os.environ[key] for key in S.PUBLIC_CONTEXT_FIELDS}
    selected=S.source_parent_environment()
    need(selected==dict(PATH=os.defpath,LANG="C.UTF-8",LC_ALL="C.UTF-8",**before_environment)
         and len(selected)==17 and len(before_environment)==14
         and {key:os.environ[key] for key in S.PUBLIC_CONTEXT_FIELDS}==before_environment,
         "only BASE3 and fourteen actual selected values, no parent environment mutation")
    return dict(name=CONTROL_NAMES[12],status="PASS",primary_present=False,complete_retention_errors=[],
        complete_forward_stages=stages,whole_inverse_equal=True,preserved_complete_regions=preserved,
        complete_Python_compilation=compiler,actual_selected_public_fields=before_environment,
        complete_outer_environment=selected,original_inner_environment=dict(
            PATH=os.defpath,LANG="C.UTF-8",LC_ALL="C.UTF-8"),
        production_deadlines_seconds=list(S.PRODUCTION_TIMEOUT_SECONDS),
        actual_native=False,actual_Torch=False,numerical_qualification=False)


def output_inventory(root):
    rows=[]
    directories=[]
    for folder,dirs,files in os.walk(root,topdown=True,followlinks=False):
        path=Path(folder)
        need(path.resolve(strict=True)==path and not path.is_symlink(),"ordinary complete output directory")
        info=path.lstat()
        need(stat.S_ISDIR(info.st_mode),"all output directories retain their actual type")
        directories.append(dict(path=str(path),stat={key:getattr(info,key) for key in FIELDS}))
        for name in dirs:
            need(not (path/name).is_symlink(),"no unbound output symlink directory")
        dirs.sort()
        for name in sorted(files):
            raw,fact=whole(path/name)
            rows.append(fact)
    return dict(regular_files=rows,directories=directories,
                file_count=len(rows),directory_count=len(directories),
                complete_file_bytes=sum(row["identity"]["bytes"] for row in rows))


def run(args):
    root=args.repository.absolute()
    output=args.output.absolute()
    need(root==Path.cwd().resolve(strict=True) and root.resolve(strict=True)==root
         and root.is_dir() and not root.is_symlink(),"actual canonical complete SOURCE repository and cwd")
    need(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12)
         and sys.flags.isolated==sys.flags.no_site==sys.flags.dont_write_bytecode==1
         and not sys.flags.optimize and __debug__,"real isolated unoptimized CPython3.12 SOURCE")
    need(args.input.absolute()==root/INPUT_PATH,"exact current source-owned input path")
    raw,input_fact=whole(root/INPUT_PATH)
    need(identity(raw)["sha256"]==args.input_sha256,"whole caller-bound SOURCE input")
    I=decode(raw)
    need(I["schema"]=="heptatorch.current-outer-supervision.source-input.v1"
         and I["status"]=="PENDING_ACTUAL_OUTER_PROCESS_TREE_SOURCE_ONLY"
         and I["prefix"]==PREFIX and I["control_names"]==CONTROL_NAMES
         and I["control_count"]==13 and type(I["control_count"]) is int
         and I["programs"]["outer"]==OUTER and I["programs"]["fixture"]==FIXTURE
         and I["production_deadlines_seconds"]==[600,2040] and I["cleanup_bound_seconds"]==30
         and I["original_inner_deadline_seconds"]==600 and I["source_timeout_seconds"]==5,
         "complete fixed control/input population and unchanged deadlines")
    need(set(I["programs"])=={"controls","outer","fixture","inner","ancestor"},"closed exact five program roles")
    source_rows={}
    for name,pin in I["programs"].items():
        checked_pin(pin)
        body,fact=whole(root/pin["path"],pin)
        source_rows[name]=dict(raw=body,fact=fact)
    need(I["programs"]["controls"]["path"]==SELF_PATH
         and Path(__file__).resolve(strict=True)==root/SELF_PATH
         and source_rows["controls"]["raw"]==Path(__file__).resolve(strict=True).read_bytes(),
         "whole exact executing SOURCE entry")
    proof_raw,proof_fact=whole(root/I["complete_derivation"]["path"],checked_pin(I["complete_derivation"]))
    derivation=decode(proof_raw)
    lineage=lineage_control(root,I,source_rows,derivation)
    S=load_module(root,OUTER,"actual_outer_supervision_under_source_control")
    selected=S.source_parent_environment()
    need(selected["GITHUB_ACTIONS"]=="true"
         and selected["GITHUB_REPOSITORY"]==I["repository"]
         and selected["GITHUB_REF"]==I["branch"] and selected["GITHUB_JOB"]==I["job"]
         and len(selected["GITHUB_SHA"])==40
         and all(c in "0123456789abcdef" for c in selected["GITHUB_SHA"]),
         "the exact real current GitHub SOURCE job and head")
    head_raw,head_fact=whole(root/".git/HEAD",maximum=128)
    need(head_raw==(selected["GITHUB_SHA"]+"\n").encode("ascii"),"actual detached current SOURCE head")
    runner,workspace=Path(selected["RUNNER_TEMP"]),Path(selected["GITHUB_WORKSPACE"])
    need(output.is_absolute() and output.parent.resolve(strict=True)==output.parent
         and not output.exists() and not output.is_symlink()
         and output.is_relative_to(runner) and output!=runner
         and not output.is_relative_to(workspace),"fresh complete SOURCE output outside all checkouts")
    output.mkdir()
    report=dict(schema=SCHEMA,status="ENTERED",input=input_fact,actual_detached_SOURCE_HEAD=head_fact,
        programs={name:dict(pin=I["programs"][name],fact=row["fact"]) for name,row in source_rows.items()},
        complete_derivation=proof_fact,actual_selected_public_context={k:selected[k] for k in S.PUBLIC_CONTEXT_FIELDS},
        complete_actual_outer_environment=selected,controls=[],control_count=13,
        production_deadlines_seconds=[600,2040],source_timeout_seconds=5,cleanup_bound_seconds=30,
        original_inner_deadline_seconds=600,original_inner_supervisor=I["programs"]["inner"],
        actual_original_inner_BASE3_preserved=True,default_console_mirroring=False,
        complete_retention_errors=[],**source_scope())
    primary=None
    calls=[
        lambda:exercise(S,root,output,CONTROL_NAMES[0],"normal",600,True,selected),
        lambda:exercise(S,root,output,CONTROL_NAMES[1],"normal",2040,True,selected),
        lambda:exercise(S,root,output,CONTROL_NAMES[2],"nonzero",10,False,selected,7),
        lambda:exercise(S,root,output,CONTROL_NAMES[3],"stdout-first",10,False,selected),
        lambda:exercise(S,root,output,CONTROL_NAMES[4],"stderr-first",10,False,selected),
        lambda:exercise(S,root,output,CONTROL_NAMES[5],"timeout-session",5,False,selected,-9,True,True),
        lambda:exercise(S,root,output,CONTROL_NAMES[6],"parent-exit",10,False,selected,23,False,True),
        lambda:wrong_starttime_control(S,root,output,selected),
        lambda:parallel_control(S,root,output,selected),
        lambda:exercise(S,root,output,CONTROL_NAMES[9],"missing-context",10,False,selected),
        lambda:deadline_refusals(S,root,output),
        lambda:mirror_refusals(S,root,output),
    ]
    for index,call in enumerate(calls):
        try:
            row=call()
            need(row["name"]==CONTROL_NAMES[index],"one exact complete SOURCE control order")
        except BaseException as error:
            row=dict(name=CONTROL_NAMES[index],status="FAIL",primary_present=True,
                complete_primary=error_value(error),complete_retention_errors=[],**source_scope())
            directory=output/CONTROL_NAMES[index]
            directory.mkdir(exist_ok=True)
            row["complete_uncaught_control_failure"]=save(directory/"uncaught-control-failure.json",row)
        report["controls"].append(row)
    lineage_dir=output/CONTROL_NAMES[12]
    lineage_dir.mkdir()
    lineage["complete_control_result"]=save(lineage_dir/"control-result.json",lineage)
    report["controls"].append(lineage)
    try:
        need([row["name"] for row in report["controls"]]==CONTROL_NAMES
             and all(row["status"]=="PASS" and row["primary_present"] is False
                     and row["complete_retention_errors"]==[] for row in report["controls"]),
             "every real SOURCE process and complete failure/cleanup/refusal control passed")
        all_runs=[]
        for row in report["controls"]:
            if "original_supervisor" in row:
                all_runs.append(row)
            if row["name"]==CONTROL_NAMES[7]:
                all_runs.append(row["details"]["complete_actual_timeout_control"])
            if row["name"]==CONTROL_NAMES[8]:
                all_runs.extend(row["details"]["complete_independent_owners"])
        need(len(all_runs)==11 and sum(row["original_supervisor"]["started"] is True for row in all_runs)==11,
             "eleven actual complete outer parents and eleven unchanged original inner invocations")
        parent_ids=[row["original_supervisor"]["pid"] for row in all_runs]
        inner_ids=[row["complete_inner_start"]["value"]["process"]["pid"] for row in all_runs]
        need(len(set(parent_ids+inner_ids))==22,"all twenty-two distinct real SOURCE fixture processes")
        report.update(actual_process_supervision=True,actual_fixture_processes=True,
            actual_outer_parent_processes=11,actual_original_inner_processes=11,
            actual_separate_session_processes=22,actual_outer_new_session_cleanup_cases=4,
            actual_expected_deadline_refusals=6,actual_expected_mirror_refusals=2,
            actual_wrong_starttime_signal_refusals=1,actual_missing_public_context_refusals=1,
            actual_bounded_parallel_outer_peak=2,passed_controls=13,
            complete_actual_parent_PIDs=parent_ids,complete_actual_inner_PIDs=inner_ids)
        need(S.source_parent_environment()==selected,"current actual selected context remains unchanged")
        for name,pin in I["programs"].items():
            need(whole(root/pin["path"],pin)==(source_rows[name]["raw"],source_rows[name]["fact"]),
                 "entire current/ancestor source physical identity after all real processes")
        need(whole(root/INPUT_PATH)==(raw,input_fact)
             and whole(root/I["complete_derivation"]["path"])==(proof_raw,proof_fact),
             "whole SOURCE declaration and derivation unchanged")
        before=output_inventory(output)
        need(exact_value(before,output_inventory(output)),"all original control outputs physically stable after stop")
        report["complete_output_inventory_before_terminal_records"]=before
        report["terminal_records_created_after_this_inventory"]=["report.json","gate-summary.json"]
        report["status"]=STATUS
    except BaseException as error:
        primary=error
        report["status"]="FAIL_ACTUAL_OUTER_PROCESS_TREE_SOURCE"
        report["complete_primary"]=error_value(error)
        try:
            report["complete_failure_output_inventory_before_terminal_records"]=output_inventory(output)
        except BaseException as secondary:
            report["complete_retention_errors"].append(error_value(secondary))
    report["primary_present"]=primary is not None
    fact=save(output/"report.json",report)
    summary=dict(schema=SCHEMA+".summary",status=report["status"],control_count=13,
        passed_controls=sum(row["status"]=="PASS" for row in report["controls"]),
        actual_outer_parent_processes=report.get("actual_outer_parent_processes"),
        actual_original_inner_processes=report.get("actual_original_inner_processes"),
        complete_report=fact,primary_present=primary is not None,**source_scope())
    save(output/"gate-summary.json",summary)
    print(json.dumps(summary,sort_keys=True,allow_nan=False),flush=True)
    if primary is not None:
        raise primary
    return report


def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository",type=Path,required=True)
    parser.add_argument("--input",type=Path,required=True)
    parser.add_argument("--input-sha256",required=True)
    parser.add_argument("--output",type=Path,required=True)
    return run(parser.parse_args())


if __name__=="__main__":
    main()
