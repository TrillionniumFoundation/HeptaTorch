#!/usr/bin/env python3
"""Real SOURCE-only parent/child fixtures for complete outer supervision."""
import argparse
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
OUTER = json.loads("{\"path\":\"continuation/current_job_supervised_context_v1/outer-supervision-v1/outer_supervision.py\",\"blob_sha\":\"99399d5dee45eb1ad3a43d809a8276797077c43b\",\"bytes\":13003,\"sha256\":\"c8ebafd67335f323c963089ff53aa1805033b3395959ecded339a7cd55724df6\"}")
INNER = json.loads('{"path":"tests/current_runtime_process.py","blob_sha":"d4341ebeaea9423433f92b1ea19807445a843724","bytes":9586,"sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"}')
SELF = PREFIX + "process_fixture.py"
FIELDS = ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")
BASE = dict(PATH=os.defpath, LANG="C.UTF-8", LC_ALL="C.UTF-8")
PUBLIC = ["GITHUB_ACTIONS","GITHUB_REPOSITORY","GITHUB_REF","GITHUB_WORKFLOW","GITHUB_JOB",
    "GITHUB_SHA","GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT","GITHUB_WORKSPACE","RUNNER_TEMP",
    "HIA_CANONICAL_NATIVE_SOURCE_DIR","UNION_SCOPE","MSE4005_SCOPE","HIA_COMMON_SOURCE_DIR"]
SCHEMA = "heptatorch.outer-supervision.actual-process-fixture.v1"


def need(value, message):
    if not value:
        raise ValueError("outer supervision actual fixture: " + message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest(),
                bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def decode(raw):
    def pairs(rows):
        value={}
        for key,item in rows:
            need(key not in value,"duplicate full JSON key")
            value[key]=item
        return value
    return json.loads(raw,object_pairs_hook=pairs,
        parse_constant=lambda value: (_ for _ in ()).throw(ValueError("nonfinite JSON")))


def whole(path, expected=None):
    path=Path(path)
    need(path.is_absolute() and path.resolve(strict=True)==path and not path.is_symlink(),
         "canonical complete file")
    before=path.lstat()
    fact={name:getattr(before,name) for name in FIELDS}
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1 and 0<=before.st_size<=16777216,
         "ordinary singly linked complete fixture file")
    with path.open("rb") as stream:
        need({name:getattr(os.fstat(stream.fileno()),name) for name in FIELDS}==fact,"same open file")
        raw=stream.read(before.st_size+1)
        need(len(raw)==before.st_size and stream.read(1)==b""
             and {name:getattr(os.fstat(stream.fileno()),name) for name in FIELDS}==fact,"full exact EOF")
    need({name:getattr(path.lstat(),name) for name in FIELDS}==fact,"same complete path")
    actual=identity(raw)
    need(expected is None or actual=={name:expected[name] for name in actual},"complete three identities")
    return raw,dict(path=str(path),identity=actual,stat=fact)


def save(path,value):
    raw=(json.dumps(value,sort_keys=True,indent=2,ensure_ascii=True,allow_nan=False)+"\n").encode()
    with Path(path).open("xb") as stream:
        need(stream.write(raw)==len(raw),"complete fixture write")
        stream.flush()
        os.fsync(stream.fileno())
    saved,fact=whole(path)
    need(saved==raw and decode(saved)==value,"complete JSON-native fixture readback")
    return fact


def module(root,pin,name):
    raw,fact=whole(root/pin["path"],pin)
    value=types.ModuleType(name)
    value.__file__=str(root/pin["path"])
    exec(compile(raw,value.__file__,"exec",dont_inherit=True,optimize=0),value.__dict__)
    need(whole(root/pin["path"],pin)==(raw,fact),"whole program unchanged")
    return value,fact


def process_value():
    raw=(Path("/proc")/str(os.getpid())/"stat").read_text().rsplit(")",1)[1].split()
    command=(Path("/proc")/str(os.getpid())/"cmdline").read_bytes()
    need(command.endswith(b"\0"),"whole actual NUL argv")
    return dict(pid=os.getpid(),ppid=os.getppid(),start_ticks=int(raw[19]),
        process_group=os.getpgrp(),session=os.getsid(0),
        argv=[x.decode("utf-8") for x in command[:-1].split(b"\0")],
        cwd=os.getcwd(),executable=os.readlink("/proc/self/exe"),
        flags=dict(isolated=sys.flags.isolated,no_site=sys.flags.no_site,
            no_user_site=sys.flags.no_user_site,ignore_environment=sys.flags.ignore_environment,
            dont_write_bytecode=sys.flags.dont_write_bytecode,optimize=sys.flags.optimize),
        implementation=sys.implementation.name,version=list(sys.version_info[:2]))


def start(args,parent):
    root=args.repository.absolute()
    out=args.output.absolute()
    need(root.resolve(strict=True)==root==Path.cwd().resolve(strict=True)
         and root.is_dir() and not root.is_symlink(),"one actual complete SOURCE checkout")
    need(Path(__file__).resolve(strict=True)==root/SELF,"the exact whole fixed process fixture")
    need(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12)
         and sys.flags.isolated==sys.flags.no_site==sys.flags.dont_write_bytecode==1
         and not sys.flags.optimize and __debug__,"actual isolated unoptimized SOURCE interpreter")
    need(out.parent.resolve(strict=True)==out.parent and not out.exists() and not out.is_symlink(),
         "fresh complete process fixture output")
    out.mkdir()
    if parent:
        expected=dict(BASE,**{key:os.environ[key] for key in PUBLIC})
        need(all(type(expected[key]) is str and expected[key] and "\0" not in expected[key] for key in PUBLIC),
             "fourteen actual complete public fields")
    else:
        expected=dict(BASE)
    need(dict(os.environ)==expected,"exact actual parent public or inner BASE3 environment")
    value=dict(schema=SCHEMA+".start",role="parent" if parent else "inner",
        action=args.action,process=process_value(),environment=expected,
        complete_program=whole(root/SELF)[1],monotonic_ns=time.monotonic_ns(),
        actual_native=False,actual_Torch=False,qualification_granted=False)
    save(out/"start.json",value)
    return root,out,value


def inner(args):
    root,out,initial=start(args,False)
    (out/"ready.flag").touch(exist_ok=False)
    os.write(1,b"INNER_READY\n")
    if args.action=="hang":
        while True:
            time.sleep(0.05)
    time.sleep(1.0 if args.action=="held" else 0.25)
    refusal=None
    if args.action=="missing-context":
        outer,source=module(root,OUTER,"actual_outer_missing_context_boundary")
        try:
            outer.source_parent_environment()
        except ValueError as error:
            need(str(error)=="missing actual public SOURCE parent context","exact real missing-context refusal")
            refusal=dict(type=type(error).__name__,message=str(error))
        else:
            raise ValueError("BASE3 child incorrectly supplied a public parent environment")
    else:
        need(args.action in ("normal","held"),"one fixed complete actual inner case")
    os.write(1,b"INNER_STDOUT\n")
    os.write(2,b"INNER_STDERR\n")
    final=dict(schema=SCHEMA+".inner",status="PASS_ACTUAL_INNER_SOURCE_FIXTURE",
        action=args.action,initial=initial,process_after=process_value(),environment_after=dict(os.environ),
        complete_expected_refusal=refusal,monotonic_ns=time.monotonic_ns(),
        actual_native=False,actual_Torch=False,qualification_granted=False)
    need(final["process_after"]==initial["process"] and final["environment_after"]==BASE,
         "whole inner process and untouched original BASE3")
    save(out/"result.json",final)
    return 0


def parent(args):
    root,out,initial=start(args,True)
    original,original_fact=module(root,INNER,"exact_unchanged_inner_supervisor")
    inner_action=("hang" if args.action in ("timeout-session","parent-exit") else
                  "held" if args.action=="normal-held" else
                  "missing-context" if args.action=="missing-context" else "normal")
    inner_out=out/"inner"
    runner=out/"inner-runner"
    runner.mkdir()
    command=[str(Path(sys.executable).resolve(strict=True)),"-I","-S","-B",str(root/SELF),
        "inner","--repository",str(root),"--output",str(inner_out),"--action",inner_action]
    save(out/"inner-command.json",dict(argv=command,cwd=str(root),timeout_seconds=600,
        complete_original_supervisor=original_fact,original_inner_environment=BASE,
        actual_native=False,actual_Torch=False))
    holder={}
    def invoke():
        try:
            holder["receipt"]=original.execute(command,runner,600,cwd=str(root),mirror_stderr=False)
        except BaseException as error:
            holder["error"]=dict(type=type(error).__name__,message=str(error),
                                complete_traceback="".join(traceback.format_exception(error)))
    if args.action=="parent-exit":
        thread=threading.Thread(target=invoke,daemon=True)
        thread.start()
        deadline=time.monotonic()+10
        while not (inner_out/"ready.flag").exists():
            need(time.monotonic()<deadline,"actual separate-session descendant started before planned parent exit")
            time.sleep(0.01)
        child_raw,child_fact=whole(inner_out/"start.json")
        child=decode(child_raw)
        need(child["process"]["ppid"]==os.getpid()
             and child["process"]["session"]==child["process"]["pid"]
             and child["process"]["session"]!=os.getsid(0),"actual new-session original inner child")
        for unused in range(20):
            os.write(1,b"PARENT_TRACKING_WINDOW\n")
            time.sleep(0.05)
        save(out/"planned-parent-exit.json",dict(schema=SCHEMA+".early-exit",
            parent=initial,complete_inner_start=child_fact,inner=child,
            original_supervisor_thread_alive=thread.is_alive(),intended_exit_code=23,
            monotonic_ns=time.monotonic_ns(),actual_native=False,actual_Torch=False))
        os._exit(23)
    invoke()
    need("error" not in holder,"original inner supervision returned without exception")
    receipt=holder["receipt"]
    need(receipt["exit_code"]==0 and receipt["stdout_EOF"] is receipt["stderr_EOF"] is True
         and receipt["cleanup_errors"]==receipt["running_descendants_after_cleanup"]==[]
         and receipt["forced_cleanup"] is False,"whole successful original inner SOURCE child")
    events=[]
    os.write(1,b"PARENT_STDOUT\n")
    os.write(2,b"PARENT_STDERR\n")
    if args.action=="stdout-first":
        events.append(dict(event="stdout-close",monotonic_ns=time.monotonic_ns()))
        sys.stdout.flush()
        os.close(1)
        time.sleep(0.3)
        os.write(2,b"PARENT_STDERR_AFTER_STDOUT_EOF\n")
        events.append(dict(event="stderr-after-stdout-close",monotonic_ns=time.monotonic_ns()))
    elif args.action=="stderr-first":
        events.append(dict(event="stderr-close",monotonic_ns=time.monotonic_ns()))
        sys.stderr.flush()
        os.close(2)
        time.sleep(0.3)
        os.write(1,b"PARENT_STDOUT_AFTER_STDERR_EOF\n")
        events.append(dict(event="stdout-after-stderr-close",monotonic_ns=time.monotonic_ns()))
    else:
        need(args.action in ("normal","normal-held","nonzero","missing-context"),"one fixed complete parent case")
    code=7 if args.action=="nonzero" else 0
    value=dict(schema=SCHEMA+".parent",status="PASS_ACTUAL_PARENT_SOURCE_FIXTURE",
        action=args.action,initial=initial,process_after=process_value(),environment_after=dict(os.environ),
        complete_inner_supervisor=receipt,complete_original_supervisor=original_fact,
        stream_events=events,intended_exit_code=code,monotonic_ns=time.monotonic_ns(),
        actual_native=False,actual_Torch=False,qualification_granted=False)
    need(value["process_after"]==initial["process"] and value["environment_after"]==initial["environment"],
         "whole actual parent and selected environment unchanged")
    save(out/"result.json",value)
    return code


def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("mode",choices=("parent","inner"))
    parser.add_argument("--repository",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--action",required=True)
    args=parser.parse_args()
    return parent(args) if args.mode=="parent" else inner(args)


if __name__=="__main__":
    raise SystemExit(main())
