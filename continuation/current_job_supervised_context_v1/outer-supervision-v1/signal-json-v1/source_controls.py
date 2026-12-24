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

PREFIX = "continuation/current_job_supervised_context_v1/outer-supervision-v1/signal-json-v1/"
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


def command_for(root,directory,action,*,executable=None):
    actual=Path(sys.executable if executable is None else executable).resolve(strict=True)
    return [str(actual),"-I","-S","-B",
        str(root/FIXTURE["path"]),"parent","--repository",str(root),
        "--output",str(directory/"fixture"),"--action",action]


def stopped_rows(S,receipt,*,allow_cleanup=True):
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
    if remaining and not allow_cleanup:
        raise ValueError("saved SOURCE incarnation is still running: "+json.dumps(rows,sort_keys=True))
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


def inspect_actual(S,root,case,command,receipt,selected,expected_exit,expected_timeout,expected_cleanup,
                   *,original_source_pid=None):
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
    after=stopped_rows(S,saved,allow_cleanup=original_source_pid is None)
    parent_raw,parent_fact=whole(case/"fixture/start.json")
    parent=decode(parent_raw)
    producer_pid=os.getpid() if original_source_pid is None else original_source_pid
    need(type(producer_pid) is int and producer_pid>0,"exact original SOURCE producer PID")
    parent_process=process_binding(parent,command,root,saved["pid"],producer_pid,selected)
    child_raw,child_fact=whole(case/"fixture/inner/start.json")
    child=decode(child_raw)
    inner_cmd_raw,inner_cmd_fact=whole(case/"fixture/inner-command.json")
    inner_command=decode(inner_cmd_raw)
    inner_action=("hang" if parent["action"] in ("timeout-session","parent-exit") else
                  "held" if parent["action"]=="normal-held" else
                  "missing-context" if parent["action"]=="missing-context" else "normal")
    expected_inner=[command[0],"-I","-S","-B",str(root/FIXTURE["path"]),
        "inner","--repository",str(root),"--output",str(case/"fixture/inner"),"--action",inner_action]
    need(inner_command["argv"]==expected_inner and inner_command["cwd"]==str(root)
         and exact_value(inner_command["complete_original_supervisor"],
                         whole(root/"tests/current_runtime_process.py")[1])
         and inner_command["actual_native"] is inner_command["actual_Torch"] is False
         and inner_command["timeout_seconds"]==600
         and type(inner_command["timeout_seconds"]) is int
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


def complete_case_readback(S,root,case,action,command,receipt,selected,
                           expected_exit,expected_timeout,expected_cleanup,*,original_source_pid=None):
    details,streams=inspect_actual(S,root,case,command,receipt,selected,expected_exit,
        expected_timeout,expected_cleanup,original_source_pid=original_source_pid)
    for role,relative in (("parent","complete_parent_start"),("inner","complete_inner_start")):
        start=details[relative]["value"]
        need(start["schema"]=="heptatorch.outer-supervision.actual-process-fixture.v1.start"
             and start["role"]==role and start["actual_native"] is start["actual_Torch"]
                is start["qualification_granted"] is False
             and type(start["monotonic_ns"]) is int and start["monotonic_ns"]>0
             and exact_value(start["complete_program"],whole(root/FIXTURE["path"],FIXTURE)[1]),
             "complete actual fixture role, source, monotonic instant and SOURCE-only scope")
    need(details["complete_parent_start"]["value"]["action"]==action,
         "one exact complete parent fixture action")
    if action not in ("timeout-session","parent-exit"):
        raw,fact=whole(case/"fixture/result.json")
        parent=decode(raw)
        iraw,ifact=whole(case/"fixture/inner/result.json")
        child=decode(iraw)
        original_raw,original_fact=whole(case/"fixture/inner-runner/runner.json")
        original=decode(original_raw)
        need(parent["status"]=="PASS_ACTUAL_PARENT_SOURCE_FIXTURE"
             and child["status"]=="PASS_ACTUAL_INNER_SOURCE_FIXTURE"
             and exact_value(parent["initial"],details["complete_parent_start"]["value"])
             and exact_value(child["initial"],details["complete_inner_start"]["value"])
             and exact_value(parent["process_after"],parent["initial"]["process"])
             and exact_value(child["process_after"],child["initial"]["process"])
             and exact_value(parent["environment_after"],selected)
             and exact_value(child["environment_after"],dict(PATH=os.defpath,LANG="C.UTF-8",LC_ALL="C.UTF-8"))
             and parent["actual_native"] is parent["actual_Torch"] is parent["qualification_granted"] is False
             and child["actual_native"] is child["actual_Torch"] is child["qualification_granted"] is False
             and exact_value(parent["complete_inner_supervisor"],original)
             and exact_value(parent["complete_original_supervisor"],
                             details["complete_inner_command"]["value"]["complete_original_supervisor"])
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
        details.update(complete_parent_result=dict(fact=fact,value=parent),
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
             and streams["stderr"]==b""
             and len(streams["stdout"])==len(b"INNER_READY\n"+b"PARENT_TRACKING_WINDOW\n"*20)
             and sorted(streams["stdout"].splitlines(keepends=True))==
                 sorted([b"INNER_READY\n"]+[b"PARENT_TRACKING_WINDOW\n"]*20),
             "entire real concurrent stream preserves every line when its producer deliberately exits")
        details["complete_planned_parent_exit"]=dict(fact=fact,value=plan)
    return details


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
        details=complete_case_readback(S,root,case,action,command,receipt,selected,
            expected_exit,expected_timeout,expected_cleanup)
        result.update(details)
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
                intentionally_wrong_incarnation=wrong,signal=int(signal.SIGSTOP),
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


def lineage_control(root,I,source_rows,derivation,*,current_context=None):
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
    if current_context is None:
        before_environment={key:os.environ[key] for key in S.PUBLIC_CONTEXT_FIELDS}
        selected=S.source_parent_environment()
        need({key:os.environ[key] for key in S.PUBLIC_CONTEXT_FIELDS}==before_environment,
             "actual SOURCE producer environment remains untouched")
    else:
        need(type(current_context) is dict and set(current_context)==set(S.PUBLIC_CONTEXT_FIELDS)
             and all(type(value) is str and value and "\0" not in value for value in current_context.values()),
             "complete caller-verified actual fourteen-field context for readonly historical SOURCE")
        before_environment=dict(current_context)
        selected=dict(PATH=os.defpath,LANG="C.UTF-8",LC_ALL="C.UTF-8",**before_environment)
    need(selected==dict(PATH=os.defpath,LANG="C.UTF-8",LC_ALL="C.UTF-8",**before_environment)
         and len(selected)==17 and len(before_environment)==14,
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
    F=load_module(root,FIXTURE,"actual_source_producer_process_reader")
    producer_process=F.process_value()
    producer_program=source_rows["controls"]["fact"]
    unused_interpreter_raw,producer_interpreter=whole(Path(producer_process["executable"]))
    report=dict(schema=SCHEMA,status="ENTERED",input=input_fact,actual_detached_SOURCE_HEAD=head_fact,
        producer_process=producer_process,producer_program=producer_program,
        producer_interpreter=producer_interpreter,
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
        need(exact_value(F.process_value(),producer_process)
             and exact_value(whole(Path(producer_process["executable"]))[1],producer_interpreter),
             "whole actual SOURCE producer process and interpreter remain unchanged")
        for name,pin in I["programs"].items():
            need(whole(root/pin["path"],pin)==(source_rows[name]["raw"],source_rows[name]["fact"]),
                 "entire current/ancestor source physical identity after all real processes")
        need(whole(root/INPUT_PATH)==(raw,input_fact)
             and whole(root/I["complete_derivation"]["path"])==(proof_raw,proof_fact),
             "whole SOURCE declaration and derivation unchanged")
        before=output_inventory(output)
        inventory_roster(output,before,terminal=False)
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




def stopped_saved_rows(value,receipt):
    need(type(value) is list and len(value)==len(receipt["tracked_processes"]),
         "complete saved stopped-incarnation population")
    for row,before in zip(value,receipt["tracked_processes"]):
        need(set(row)=={"original","after","original_incarnation_stopped","disposition"}
             and exact_value(row["original"],before) and row["original_incarnation_stopped"] is True,
             "each saved stopped row binds the whole original owned incarnation")
        after=row["after"]
        if after is None:
            need(row["disposition"]=="absent","saved absent incarnation")
        else:
            need(type(after) is dict
                 and set(after)=={"state","ppid","process_group","session","start_ticks"}
                 and type(after["state"]) is str and len(after["state"])==1
                 and all(type(after[k]) is int and after[k]>=0
                         for k in ("ppid","process_group","session","start_ticks")),
                 "whole saved post-cleanup process-table row")
            reused=after["start_ticks"]!=before["start_ticks"]
            need((reused and row["disposition"]=="reused-unrelated-incarnation") or
                 (not reused and after["state"] in ("Z","X")
                  and row["disposition"]=="stopped-zombie-or-dead"),
                 "saved evidence never reclassifies a live owned process as stopped")


def retained_control(case,value):
    need(type(value) is dict and value["status"]=="PASS"
         and value["primary_present"] is False and value["complete_retention_errors"]==[],
         "each entire retained control succeeded with no hidden primary or retention error")
    raw,fact=whole(case/"control-result.json")
    saved=decode(raw)
    need(exact_value(fact,value["complete_control_result"])
         and exact_value(saved,{k:v for k,v in value.items() if k!="complete_control_result"}),
         "entire actual control-result file and its strict nonrecursive appended identity")
    return dict(fact=fact,value=saved)


def retained_case(S,root,case,value,action,seconds,production,selected,producer,exit_code=0,
                  timed_out=False,forced_cleanup=False):
    actual=retained_control(case,value)
    command=command_for(root,case,action,executable=producer["executable"])
    need(value["name"]==case.name and value["action"]==action
         and type(value["timeout_seconds"]) is int and value["timeout_seconds"]==seconds
         and value["production_API_used"] is production
         and type(value["original_inner_timeout_seconds"]) is int
         and value["original_inner_timeout_seconds"]==600 and value["command"]==command
         and type(value["monotonic_started_ns"]) is type(value["monotonic_stopped_ns"]) is int
         and value["monotonic_started_ns"]>0
         and 0<value["monotonic_stopped_ns"]-value["monotonic_started_ns"]<(seconds+30)*1000000000,
         "exact saved case action, actual executable, original deadline and bounded stopped interval")
    for key,expected in source_scope().items():
        need(exact_value(value[key],expected),"actual source-only case scope "+key)
    receipt=value["original_supervisor"]
    need(type(receipt["timeout_seconds"]) is int and receipt["timeout_seconds"]==seconds,
         "original runner bound to the exact case deadline")
    now=complete_case_readback(S,root,case,action,command,receipt,selected,
        exit_code,timed_out,forced_cleanup,original_source_pid=producer["pid"])
    stopped_saved_rows(value["complete_stopped_process_readback"],receipt)
    for key,item in now.items():
        if key!="complete_stopped_process_readback":
            need(exact_value(value[key],item),"entire historical case readback agrees: "+key)
    need(value["monotonic_started_ns"]<=now["complete_parent_start"]["value"]["monotonic_ns"]
         <value["monotonic_stopped_ns"],"actual fixture start belongs to saved invocation interval")
    return dict(complete_control_result=actual,
        complete_original_supervisor=receipt,
        complete_readback=now,
        original_stopped_process_readback=value["complete_stopped_process_readback"],
        current_readonly_stopped_process_readback=now["complete_stopped_process_readback"])


def retained_refusals(root,output,controls,producer):
    deadline=controls[10]
    mirror=controls[11]
    expected_values=[True,600.0,2040.0,0,599,2041]
    group=output/CONTROL_NAMES[10]
    d=deadline["details"]
    need(set(d)=={"complete_refusals","expected_refusal_count"}
         and type(d["expected_refusal_count"]) is int and d["expected_refusal_count"]==6
         and len(d["complete_refusals"])==6,"whole six deadline refusal records")
    for ordinal,(row,wanted) in enumerate(zip(d["complete_refusals"],expected_values)):
        error=row["expected_refusal"]
        need(set(row)=={"value","type","expected_refusal","output_observed_absent","actual_process_started"}
             and exact_value(row["value"],wanted) and row["type"]==type(wanted).__name__
             and row["output_observed_absent"] is True and row["actual_process_started"] is False
             and set(error)=={"type","message","complete_traceback","notes"}
             and error["type"]=="ValueError"
             and error["message"]=="exact outer SOURCE600 or collector2040 deadline"
             and type(error["complete_traceback"]) is str and error["complete_traceback"]
             and error["notes"]==[],"every original exact type/value refusal and full exception")
        path=group/("not-created-"+str(ordinal))
        need(not path.exists() and not path.is_symlink(),"refused deadline still created no process output")
    m=mirror["details"]
    need(set(m)=={"complete_refusals","expected_refusal_count"}
         and type(m["expected_refusal_count"]) is int and m["expected_refusal_count"]==2
         and len(m["complete_refusals"])==2,"both original explicit mirror refusals")
    readbacks=[]
    for role,row in zip(("stdout","stderr"),m["complete_refusals"]):
        directory=output/CONTROL_NAMES[11]/role
        raw,fact=whole(directory/"runner.json")
        receipt=decode(raw)
        supplied=dict(mirror_stdout=False,mirror_stderr=False)
        supplied["mirror_"+role]=0
        error=row["complete_exception"]
        need(set(row)=={"role","supplied","complete_exception","complete_original_receipt","actual_process_started"}
             and row["role"]==role and exact_value(row["supplied"],supplied)
             and row["actual_process_started"] is False
             and exact_value(row["complete_original_receipt"],dict(fact=fact,value=receipt))
             and error["type"]=="TypeError"
             and error["message"]=="mirror_"+role+" must be an explicit bool"
             and type(error["complete_traceback"]) is str and error["complete_traceback"]
             and error["notes"]==[],"entire mirror exception and original physical receipt")
        command=command_for(root,output/CONTROL_NAMES[11],"normal",executable=producer["executable"])
        need(receipt["argv"]==command and type(receipt["timeout_seconds"]) is int
             and receipt["timeout_seconds"]==10 and receipt["started"] is False and "pid" not in receipt
             and receipt["stdout_EOF"] is receipt["stderr_EOF"] is receipt["forced_cleanup"] is False
             and exact_value(receipt["stderr_mirrored"],supplied["mirror_stderr"])
             and type(receipt["stdout_bytes"]) is type(receipt["stderr_bytes"]) is int
             and receipt["stdout_bytes"]==receipt["stderr_bytes"]==0
             and receipt["stdout_sha256"]==receipt["stderr_sha256"]==identity(b"")["sha256"]
             and receipt["execution_error"]==dict(type="TypeError",message=error["message"])
             and set(receipt)=={"argv","timeout_seconds","started","stdout_EOF","stderr_EOF",
                 "forced_cleanup","stderr_mirrored","execution_error","elapsed_seconds",
                 "stdout_bytes","stdout_sha256","stderr_bytes","stderr_sha256"},
             "complete original pre-spawn exception receipt, no hidden started process")
        need(not (directory/"runner.stdout").exists() and not (directory/"runner.stderr").exists(),
             "both refused mirror options left streams absent")
        readbacks.append(dict(role=role,fact=fact,value=receipt))
    return dict(complete_deadline_refusals=d,complete_mirror_refusals=m,
                complete_mirror_receipt_readbacks=readbacks)


def retained_parallel_and_wrong_start(output,controls):
    wrong=controls[7]["details"]
    need(set(wrong)=={"complete_wrong_starttime_refusal","complete_actual_timeout_control"},
         "closed wrong-incarnation refusal and its whole actual cleanup")
    raw,fact=whole(output/CONTROL_NAMES[7]/"wrong-starttime-refusal.json")
    original=decode(raw)
    need(exact_value(original,wrong["complete_wrong_starttime_refusal"]),
         "whole exact wrong-incarnation refusal readback")
    actual=wrong["complete_actual_timeout_control"]
    before=original["actual_before"]
    after=original["actual_after"]
    parent=actual["complete_parent_start"]
    need(exact_value(original["complete_actual_parent_start"],parent["fact"])
         and exact_value(original["intentionally_wrong_incarnation"],
                         dict(before,start_ticks=before["start_ticks"]+1))
         and type(before["start_ticks"]) is type(after["start_ticks"]) is int
         and before["start_ticks"]==after["start_ticks"]==parent["value"]["process"]["start_ticks"]
         and before["session"]==after["session"]==parent["value"]["process"]["pid"]
         and before["state"] not in ("Z","X","T") and after["state"] not in ("Z","X","T")
         and type(original["signal"]) is int and original["signal"]==signal.SIGSTOP
         and original["signal_sent"] is False
         and original["no_foreign_or_reused_process_signalled"] is True,
         "actual stale-starttime pidfd refusal preserved the correct live incarnation")
    pair=controls[8]["details"]
    need(set(pair)=={"complete_independent_owners","complete_observed_owner_intervals",
         "actual_peak_outer_parents","both_original_inner_supervisors_still_BASE3",
         "original_inner_deadline_seconds","process_tree_ownership_crossed"},
         "closed complete two-owner observed SOURCE proof")
    success,timeout=pair["complete_independent_owners"]
    p=success["complete_parent_start"]["value"]
    q=timeout["complete_parent_start"]["value"]
    end=success["complete_parent_result"]["value"]["monotonic_ns"]
    need(max(p["monotonic_ns"],q["monotonic_ns"])<end<timeout["monotonic_stopped_ns"],
         "two actual independent owners overlapped before the successful invocation stopped")
    first={x["pid"] for x in success["original_supervisor"]["tracked_processes"]}
    second={x["pid"] for x in timeout["original_supervisor"]["tracked_processes"]}
    need(first.isdisjoint(second) and len(first)==len(second)==2
         and success["original_supervisor"]["terminated_process_groups"]==[]
         and timeout["original_supervisor"]["terminated_process_groups"],
         "actual failed-owner cleanup never borrowed the other owner's PID authority")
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
        need(0<=active<=2,"complete observed owner interval bound")
    need(active==0 and peak==2
         and exact_value(pair["complete_observed_owner_intervals"],events)
         and type(pair["actual_peak_outer_parents"]) is int and pair["actual_peak_outer_parents"]==peak
         and pair["both_original_inner_supervisors_still_BASE3"] is True
         and type(pair["original_inner_deadline_seconds"]) is int and pair["original_inner_deadline_seconds"]==600
         and pair["process_tree_ownership_crossed"] is False,
         "all recorded concurrency facts recomputed from complete actual invocation records")
    return dict(complete_wrong_starttime=dict(fact=fact,value=original),
                complete_parallel_intervals=events,actual_peak_outer_parents=peak)


def expected_output_roster(*,terminal):
    directories={""}
    files=set()
    specifications=[
        (CONTROL_NAMES[0],"normal"),(CONTROL_NAMES[1],"normal"),
        (CONTROL_NAMES[2],"normal"),(CONTROL_NAMES[3],"normal"),
        (CONTROL_NAMES[4],"normal"),(CONTROL_NAMES[5],"timeout"),
        (CONTROL_NAMES[6],"early"),(CONTROL_NAMES[7]+"/actual","timeout"),
        (CONTROL_NAMES[8]+"/success","normal"),(CONTROL_NAMES[8]+"/timeout","timeout"),
        (CONTROL_NAMES[9],"normal")]
    for prefix,kind in specifications:
        for relative in ("","runner","fixture","fixture/inner","fixture/inner-runner"):
            directories.add(prefix+("/"+relative if relative else ""))
        common=("control-result.json","runner/runner.json","runner/runner.stdout","runner/runner.stderr",
                "fixture/start.json","fixture/inner-command.json","fixture/inner/start.json",
                "fixture/inner/ready.flag","fixture/inner-runner/runner.stdout",
                "fixture/inner-runner/runner.stderr")
        files.update(prefix+"/"+relative for relative in common)
        if kind=="normal":
            files.update(prefix+"/"+relative for relative in (
                "fixture/result.json","fixture/inner/result.json","fixture/inner-runner/runner.json"))
        elif kind=="early":
            files.add(prefix+"/fixture/planned-parent-exit.json")
    for ordinal in (7,8,10,11,12):
        directories.add(CONTROL_NAMES[ordinal])
        files.add(CONTROL_NAMES[ordinal]+"/control-result.json")
    files.add(CONTROL_NAMES[7]+"/wrong-starttime-refusal.json")
    for role in ("stdout","stderr"):
        directories.add(CONTROL_NAMES[11]+"/"+role)
        files.add(CONTROL_NAMES[11]+"/"+role+"/runner.json")
    if terminal:
        files.update(("report.json","gate-summary.json"))
    need(len(files)==(142 if terminal else 140) and len(directories)==63,
         "whole explicit actual SOURCE output roster")
    return dict(regular_files=sorted(files),directories=sorted(directories))


def inventory_roster(output,inventory,*,terminal):
    expected=expected_output_roster(terminal=terminal)
    regular=[Path(row["path"]).relative_to(output).as_posix() for row in inventory["regular_files"]]
    directories=[("" if Path(row["path"])==output else Path(row["path"]).relative_to(output).as_posix())
                 for row in inventory["directories"]]
    need(len(set(regular))==len(regular) and len(set(directories))==len(directories)
         and sorted(regular)==expected["regular_files"] and sorted(directories)==expected["directories"]
         and type(inventory["file_count"]) is type(inventory["directory_count"]) is int
         and inventory["file_count"]==len(regular) and inventory["directory_count"]==len(directories)
         and type(inventory["complete_file_bytes"]) is int
         and inventory["complete_file_bytes"]==sum(row["identity"]["bytes"] for row in inventory["regular_files"]),
         "no unknown, missing, duplicate or special path in the complete actual SOURCE tree")
    return expected


def retained_tree(output,report,main_fact,summary_fact):
    before=report["complete_output_inventory_before_terminal_records"]
    inventory_roster(output,before,terminal=False)
    current=output_inventory(output)
    roster=inventory_roster(output,current,terminal=True)
    need(exact_value(current,output_inventory(output)),"entire stopped SOURCE tree stable across two physical scans")
    expected_files={row["path"]:row for row in before["regular_files"]}
    expected_files.update({main_fact["path"]:main_fact,summary_fact["path"]:summary_fact})
    actual_files={row["path"]:row for row in current["regular_files"]}
    need(exact_value(expected_files,actual_files),"every original and terminal raw file retains every byte and physical identity")
    old_dirs={row["path"]:row for row in before["directories"]}
    new_dirs={row["path"]:row for row in current["directories"]}
    need(set(old_dirs)==set(new_dirs),"all complete original output directories remain present")
    for path,row in old_dirs.items():
        if path==str(output):
            for name in ("st_dev","st_ino","st_mode","st_nlink"):
                need(type(row["stat"][name]) is int
                     and exact_value(row["stat"][name],new_dirs[path]["stat"][name]),
                     "same original SOURCE root despite the two explicitly added terminal records")
        else:
            need(exact_value(row,new_dirs[path]),"whole unchanged case directory physical facts")
    return dict(complete_original_inventory=before,complete_current_inventory=current,
        complete_expected_roster=roster,original_root_before_terminal_records=old_dirs[str(output)],
        current_root_after_terminal_records=new_dirs[str(output)],
        root_terminal_creation_changes_limited_to=["st_size","st_mtime_ns","st_ctime_ns"])


def retained_producer(S,root,output,report,input_pin,current_context):
    process=report["producer_process"]
    need(type(process) is dict and set(process)=={
        "pid","ppid","start_ticks","process_group","session","argv","cwd","executable",
        "flags","implementation","version"},"whole actual SOURCE producer process record")
    for name in ("pid","ppid","start_ticks","process_group","session"):
        need(type(process[name]) is int and process[name]>0,"exact original SOURCE producer integer "+name)
    need(process["cwd"]==str(root) and process["implementation"]=="cpython"
         and exact_value(process["version"],[3,12])
         and exact_value(process["flags"],dict(isolated=1,no_site=1,no_user_site=1,
             ignore_environment=1,dont_write_bytecode=1,optimize=0)),
         "original SOURCE producer's actual isolated CPython context")
    argv=process["argv"]
    need(type(argv) is list and len(argv)==13
         and all(type(item) is str and item and "\0" not in item for item in argv)
         and argv[1:4]==["-I","-S","-B"],
         "whole original SOURCE producer argv")
    program=Path(argv[4])
    if not program.is_absolute():
        program=root/program
    need(program.resolve(strict=True)==root/SELF_PATH
         and argv[5:]==["--repository",str(root),"--input",str(root/INPUT_PATH),
             "--input-sha256",input_pin["sha256"],"--output",str(output)],
         "complete actual SOURCE invocation and input/output option order")
    executable=Path(process["executable"])
    need(executable.is_absolute() and executable.resolve(strict=True)==executable
         and not executable.is_symlink(),"actual retained SOURCE producer executable")
    unused,program_fact=whole(root/SELF_PATH)
    unused,interpreter_fact=whole(executable)
    need(exact_value(program_fact,report["producer_program"])
         and exact_value(interpreter_fact,report["producer_interpreter"])
         and exact_value(program_fact,report["programs"]["controls"]["fact"]),
         "entire original SOURCE producer program and interpreter identity")
    try:
        after=S.process_row(process["pid"])
    except (FileNotFoundError,ProcessLookupError):
        after=None
    need(after is None or after["start_ticks"]!=process["start_ticks"] or after["state"] in ("Z","X"),
         "actual original SOURCE producer has stopped before historical whole-tree reading")
    return dict(complete_original_process=process,complete_original_program=program_fact,
        complete_original_interpreter=interpreter_fact,current_readonly_process_row=after,
        original_incarnation_stopped=True,signals_sent=False)


def read_stopped_source(producer_root,source_output,*,current_context,source_input_pin):
    """Read the complete actual 13-control tree after its SOURCE producer stopped.

    current_context is the caller's fourteen verified public job fields. This
    reader never fabricates environment values, starts a process or sends a signal.
    Original process witnesses remain distinct from this reader and from /proc
    rows that may change as a stopped zombie is reaped.
    """
    root=Path(producer_root)
    output=Path(source_output)
    input_pin=checked_pin(source_input_pin)
    need(root.is_absolute() and root.resolve(strict=True)==root and root.is_dir() and not root.is_symlink()
         and output.is_absolute() and output.resolve(strict=True)==output
         and output.is_dir() and not output.is_symlink(),"canonical complete retained SOURCE roots")
    need(input_pin["path"]==INPUT_PATH and Path(__file__).resolve(strict=True)==root/SELF_PATH,
         "one exact SOURCE reader module and input in the original producer checkout")
    input_raw,input_fact=whole(root/INPUT_PATH,input_pin)
    I=decode(input_raw)
    need(I["schema"]=="heptatorch.current-outer-supervision.source-input.v1"
         and I["status"]=="PENDING_ACTUAL_OUTER_PROCESS_TREE_SOURCE_ONLY"
         and I["prefix"]==PREFIX and I["control_names"]==CONTROL_NAMES
         and type(I["control_count"]) is int and I["control_count"]==13
         and set(I["programs"])=={"controls","outer","fixture","inner","ancestor"}
         and exact_value(I["programs"]["outer"],OUTER) and exact_value(I["programs"]["fixture"],FIXTURE)
         and exact_value(I["production_deadlines_seconds"],[600,2040])
         and type(I["cleanup_bound_seconds"]) is int and I["cleanup_bound_seconds"]==30
         and type(I["original_inner_deadline_seconds"]) is int and I["original_inner_deadline_seconds"]==600
         and type(I["source_timeout_seconds"]) is int and I["source_timeout_seconds"]==5,
         "whole caller-bound actual SOURCE input and complete production bounds")
    source_rows={}
    for name,pin in I["programs"].items():
        body,fact=whole(root/checked_pin(pin)["path"],pin)
        source_rows[name]=dict(raw=body,fact=fact)
    need(I["programs"]["controls"]["path"]==SELF_PATH
         and exact_value(I["programs"]["controls"],dict(path=SELF_PATH,**identity(source_rows["controls"]["raw"]))),
         "whole currently executing stopped reader source")
    proof_raw,proof_fact=whole(root/checked_pin(I["complete_derivation"])["path"],I["complete_derivation"])
    proof=decode(proof_raw)
    S=load_module(root,OUTER,"readonly_complete_outer_source_supervision")
    need(type(current_context) is dict and set(current_context)==set(S.PUBLIC_CONTEXT_FIELDS)
         and all(type(value) is str and value and "\0" not in value for value in current_context.values())
         and current_context["GITHUB_ACTIONS"]=="true"
         and current_context["GITHUB_REPOSITORY"]==I["repository"]
         and current_context["GITHUB_REF"]==I["branch"]
         and current_context["GITHUB_JOB"]==I["job"]
         and len(current_context["GITHUB_SHA"])==40
         and all(c in "0123456789abcdef" for c in current_context["GITHUB_SHA"])
         and all(current_context[name].isdigit() and int(current_context[name])>0
                 for name in ("GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT")),
         "complete current actual job context, without accepting a different run or head")
    runner=Path(current_context["RUNNER_TEMP"])
    workspace=Path(current_context["GITHUB_WORKSPACE"])
    need(runner.resolve(strict=True)==runner and workspace.resolve(strict=True)==workspace
         and output.is_relative_to(runner) and output!=runner and not output.is_relative_to(workspace),
         "retained SOURCE tree belongs to the current job's external output scope")
    head_raw,head_fact=whole(root/".git/HEAD",maximum=128)
    need(head_raw==(current_context["GITHUB_SHA"]+"\n").encode("ascii"),
         "same detached actual current producer checkout")
    main_raw,main_fact=whole(output/"report.json")
    summary_raw,summary_fact=whole(output/"gate-summary.json")
    report,summary=decode(main_raw),decode(summary_raw)
    selected=dict(PATH=os.defpath,LANG="C.UTF-8",LC_ALL="C.UTF-8",**current_context)
    need(report["schema"]==SCHEMA and report["status"]==STATUS
         and report["primary_present"] is False and report["complete_retention_errors"]==[]
         and exact_value(report["input"],input_fact)
         and exact_value(report["actual_detached_SOURCE_HEAD"],head_fact)
         and exact_value(report["complete_derivation"],proof_fact)
         and exact_value(report["actual_selected_public_context"],current_context)
         and exact_value(report["complete_actual_outer_environment"],selected)
         and exact_value(report["programs"],{name:dict(pin=I["programs"][name],fact=row["fact"])
                                             for name,row in source_rows.items()}),
         "whole actual SOURCE main report belongs to these exact current files and job")
    fixed=dict(control_count=13,production_deadlines_seconds=[600,2040],
        source_timeout_seconds=5,cleanup_bound_seconds=30,original_inner_deadline_seconds=600,
        original_inner_supervisor=I["programs"]["inner"],actual_original_inner_BASE3_preserved=True,
        default_console_mirroring=False,actual_process_supervision=True,actual_fixture_processes=True,
        actual_outer_parent_processes=11,actual_original_inner_processes=11,actual_separate_session_processes=22,
        actual_outer_new_session_cleanup_cases=4,actual_expected_deadline_refusals=6,
        actual_expected_mirror_refusals=2,actual_wrong_starttime_signal_refusals=1,
        actual_missing_public_context_refusals=1,actual_bounded_parallel_outer_peak=2,passed_controls=13,
        terminal_records_created_after_this_inventory=["report.json","gate-summary.json"],**source_scope())
    for key,value in fixed.items():
        need(exact_value(report[key],value),"whole exact actual SOURCE scope/count "+key)
    expected_summary=dict(schema=SCHEMA+".summary",status=STATUS,control_count=13,passed_controls=13,
        actual_outer_parent_processes=11,actual_original_inner_processes=11,
        complete_report=main_fact,primary_present=False,**source_scope())
    need(exact_value(summary,expected_summary),"entire summary reconstructed from the complete main report")
    producer_readback=retained_producer(S,root,output,report,input_pin,current_context)
    producer=report["producer_process"]
    controls=report["controls"]
    need(type(controls) is list and len(controls)==13
         and [row["name"] for row in controls]==CONTROL_NAMES,"all actual control groups in original order")
    control_files=[]
    for name,row in zip(CONTROL_NAMES,controls):
        control_files.append(retained_control(output/name,row))
    case_specs=[
        (0,controls[0],output/CONTROL_NAMES[0],"normal",600,True,0,False,False),
        (1,controls[1],output/CONTROL_NAMES[1],"normal",2040,True,0,False,False),
        (2,controls[2],output/CONTROL_NAMES[2],"nonzero",10,False,7,False,False),
        (3,controls[3],output/CONTROL_NAMES[3],"stdout-first",10,False,0,False,False),
        (4,controls[4],output/CONTROL_NAMES[4],"stderr-first",10,False,0,False,False),
        (5,controls[5],output/CONTROL_NAMES[5],"timeout-session",5,False,-9,True,True),
        (6,controls[6],output/CONTROL_NAMES[6],"parent-exit",10,False,23,False,True),
        (7,controls[7]["details"]["complete_actual_timeout_control"],output/CONTROL_NAMES[7]/"actual",
             "timeout-session",5,False,-9,True,True),
        (8,controls[8]["details"]["complete_independent_owners"][0],output/CONTROL_NAMES[8]/"success",
             "normal-held",10,False,0,False,False),
        (8,controls[8]["details"]["complete_independent_owners"][1],output/CONTROL_NAMES[8]/"timeout",
             "timeout-session",5,False,-9,True,True),
        (9,controls[9],output/CONTROL_NAMES[9],"missing-context",10,False,0,False,False)]
    case_readbacks=[]
    for ordinal,row,path,action,seconds,production,exit_code,timed,cleanup in case_specs:
        item=retained_case(S,root,path,row,action,seconds,production,selected,producer,
                          exit_code,timed,cleanup)
        case_readbacks.append(dict(control_ordinal=ordinal,complete_actual_case=item))
    parent_ids=[row["original_supervisor"]["pid"] for unused,row,*rest in case_specs]
    inner_ids=[row["complete_inner_start"]["value"]["process"]["pid"] for unused,row,*rest in case_specs]
    need(len(case_specs)==11 and len(set(parent_ids+inner_ids))==22
         and exact_value(report["complete_actual_parent_PIDs"],parent_ids)
         and exact_value(report["complete_actual_inner_PIDs"],inner_ids),
         "all eleven original parent/inner invocations and all twenty-two actual separate sessions")
    concurrency=retained_parallel_and_wrong_start(output,controls)
    refusals=retained_refusals(root,output,controls,producer)
    lineage=lineage_control(root,I,source_rows,proof,current_context=current_context)
    need(exact_value(lineage,{k:v for k,v in controls[12].items() if k!="complete_control_result"}),
         "entire saved source derivation, compile population and exact environment proof recomputed")
    tree=retained_tree(output,report,main_fact,summary_fact)
    need(whole(output/"report.json")== (main_raw,main_fact)
         and whole(output/"gate-summary.json")== (summary_raw,summary_fact)
         and whole(root/INPUT_PATH,input_pin)==(input_raw,input_fact),
         "whole terminal records and SOURCE input unchanged after all stopped evidence")
    for name,row in source_rows.items():
        need(whole(root/I["programs"][name]["path"],I["programs"][name])==(row["raw"],row["fact"]),
             "whole source program remains physically unchanged after historical reading")
    need(whole(root/I["complete_derivation"]["path"],I["complete_derivation"])==(proof_raw,proof_fact),
         "whole source proof remains physically unchanged")
    return dict(schema=SCHEMA+".complete-stopped-readback",
        status="PASS_COMPLETE_ACTUAL_OUTER_SOURCE_STOPPED_READBACK_ONLY",
        current_context=dict(current_context),source_input=dict(pin=input_pin,fact=input_fact,value=I),
        complete_source_programs=report["programs"],complete_source_derivation=dict(fact=proof_fact,value=proof),
        original_main_report=dict(fact=main_fact,value=report),
        original_gate_summary=dict(fact=summary_fact,value=summary),
        complete_producer_readback=producer_readback,complete_original_control_files=control_files,
        complete_actual_case_readbacks=case_readbacks,complete_refusal_readback=refusals,
        complete_concurrency_readback=concurrency,complete_lineage_readback=lineage,
        complete_output_tree_readback=tree,control_count=13,actual_outer_parent_processes=11,
        actual_original_inner_processes=11,all_original_incarnations_stopped=True,
        readonly_consumer=True,consumer_started_processes=False,consumer_signals_sent=False,
        numerical_qualification=False,actual_native=False,actual_Torch=False,
        full_PyTorch_qualification=False)


if __name__=="__main__":
    main()
