#!/usr/bin/env python3
"""Acquire real selected provenance, then invoke the fixed portable power controller."""
import argparse
import base64
import contextlib
import hashlib
import json
import os
from pathlib import Path
import selectors
import signal
import stat
import subprocess
import sys
import time
import types

PREFIX = "continuation/i64_tensor_power_v1/portable-private-import-actions-v1"
FIXED = json.loads(r'''{"controller_input":{"path":"continuation/i64_tensor_power_v1/portable-private-import-workflow-v1/workflow-input.json","blob_sha":"bf8168075040b9dce1ddcb823a622ee3c1922a3f","bytes":85136,"sha256":"0fa55801889f0b1a954767ef980a9c095eef7af03f3e3cb81ad5e2033ba13041"},"controller":{"path":"continuation/i64_tensor_power_v1/portable-private-import-workflow-v1/controller.py","blob_sha":"444705fd850db7fb5d74c0236b1fa2b1e68fc9ad","bytes":42200,"sha256":"3b9cb77765fbab5a77e831fb2376f5b82c7bbf3123ef261e0a9d7494fd054505"},"preflight":{"path":"continuation/i64_tensor_power_v1/portable-private-import-workflow-v1/preflight.py","blob_sha":"6f550d08383a9ca2c91c5405225fa9de1003c26d","bytes":8619,"sha256":"9c5da314a249b34134368561a5afc0d3baa248ab755300eb9a8535bef031ff42"},"acquisition_input":{"path":"continuation/pytorch_portable_private_import_origin_oracle_v1/acquisition-v1/input.json","blob_sha":"61c5590198b542b6988e669bf218c2ff1d4cacbe","bytes":15158,"sha256":"90319520d378a88c48669786c318e33577c756f65aaf29a68902319e10a4756b"},"acquisition_support":{"path":"continuation/pytorch_portable_private_import_origin_oracle_v1/acquisition-v1/support.py","blob_sha":"0e5f964a3a935ea19208a85c2ca2565df7a9950b","bytes":28089,"sha256":"837b929870a22a22f69e78466c9e8229f23175de4cf6e98c9b43c773418c808a"},"acquire":{"path":"continuation/pytorch_portable_private_import_origin_oracle_v1/acquisition-v1/acquire_artifact.py","blob_sha":"23007bbddf6f9f324a0317550024c13c0d14eeb0","bytes":24476,"sha256":"f150bd6fab0800bf359d92b6ce518950d974b582b2100d7d602745744af10b4c"},"producer_checkout":{"path":"continuation/pytorch_portable_private_import_origin_oracle_v1/acquisition-v1/checkout_producer.py","blob_sha":"ed62d1a272e52f948b6f4a63a781e262977dc5ae","bytes":18939,"sha256":"f16aba142058b509603bb5b857b2441685d943c029c79fa976de5eb93ccc2a79"},"common":{"path":"continuation/pytorch_portable_private_import_origin_oracle_v1/common.py","blob_sha":"25b4e00a48eea22b06d83030c3d609793e1d5f9a","bytes":16402,"sha256":"6bc63fa88bc2de91b3324231e4e05597af2f64c5283dc55723832a0b4c5f6e17"},"supervisor":{"blob_sha":"d4341ebeaea9423433f92b1ea19807445a843724","bytes":9586,"path":"tests/current_runtime_process.py","sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"},"emitter":{"blob_sha":"d45fe0ba7ca6e6c13ba38c7c9c1bd94924c44433","bytes":16093,"path":"continuation/retained_r46_hardsigmoid_source_v1/helpers/emit_complete_outputs.py","sha256":"337c3e7d3a3abf478b73aef1b91417fa8d243474f0e5489a9439eaa9f48c2e72"},"base_workflow":{"blob_sha":"04d8c458f6de2ba2481d7a2c1b1f770ea1b4160e","bytes":21565,"path":"tools/current_operator_profile_v1/workflow.py","sha256":"01d5b926bea1c47deaf9a11082beaac55d6ad753f3db17a56722a912f139bc19"},"cases":{"blob_sha":"959cb89c7c4774fd51ac67920cd1076c317e1a65","bytes":30123,"path":"continuation/i64_tensor_power_v1/functional-v1/cases.json","sha256":"a5aec47157d911263b9657080c84ef8f5e3b364acce28dc3bab2d437277f1381"}}''')
SCHEMA = "heptatorch.portable-power.root-seed-actions.v1"
SELECTION = PREFIX + "/actual-producer-selection.json"
JOB = "portable-pytorch-source-oracle"
SCOPE = "heptatorch-i64-power-portable-actions"
BASE3 = dict(PATH=os.defpath, LANG="C.UTF-8", LC_ALL="C.UTF-8")
PUBLIC_KEYS = ("GITHUB_REPOSITORY", "GITHUB_SHA", "GITHUB_REF", "GITHUB_WORKFLOW",
               "GITHUB_JOB", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT", "GITHUB_ACTOR",
               "GITHUB_EVENT_NAME", "GITHUB_SERVER_URL", "GITHUB_WORKSPACE", "RUNNER_TEMP")
TOKEN = "HEPTATORCH_ACQUISITION_TOKEN"
CAPS = dict(artifact=1200, producer=600, retained=600)
SUPERVISION_CAPS = dict(artifact=1230, producer=630, retained=630)
SETUP_SECONDS = 20
ACQUIRE_SECONDS = 1370
POST_READ_SECONDS = 60
REPORT_LIMIT = 512 << 20
STREAM_LIMIT = 64 << 20

def need(ok, message):
    if not ok:
        raise ValueError(message)

@contextlib.contextmanager
def stage_deadline(seconds, label):
    need(type(seconds) is int and seconds > 0, "positive fixed deadline")
    start = time.monotonic()
    old_handler = signal.getsignal(signal.SIGALRM)
    old_timer = signal.getitimer(signal.ITIMER_REAL)
    expired = [False]
    def handler(signum, frame):
        expired[0] = True
        raise TimeoutError(label)
    signal.signal(signal.SIGALRM, handler)
    delay = min(seconds, old_timer[0]) if old_timer[0] > 0 else seconds
    signal.setitimer(signal.ITIMER_REAL, delay)
    primary = None
    try:
        yield
    except BaseException as error:
        primary = error
        raise
    finally:
        elapsed = time.monotonic() - start
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old_handler)
        if old_timer[0] > 0:
            signal.setitimer(signal.ITIMER_REAL, max(0.000001, old_timer[0] - elapsed), old_timer[1])
        if primary is None:
            need(not expired[0] and elapsed < seconds, "fixed deadline completed: " + label)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw,
                                     usedforsecurity=False).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def plain(value):
    path = Path(value).absolute()
    need(path.resolve() == path and all(not p.is_symlink() for p in (path, *path.parents)),
         "canonical path and complete ordinary ancestors")
    return path

def whole(path, expected=None, limit=REPORT_LIMIT):
    path = plain(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
         and 0 <= before.st_size <= limit, "complete bounded regular file")
    with path.open("rb") as handle:
        opened = os.fstat(handle.fileno())
        raw = handle.read(limit + 1)
        after = os.fstat(handle.fileno())
    keys = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
            "st_size", "st_mtime_ns", "st_ctime_ns")
    final = path.lstat()
    need(len(raw) == before.st_size and all(getattr(before,k) == getattr(opened,k)
         == getattr(after,k) == getattr(final,k) for k in keys), "complete current file and all nine physical fields")
    if expected is not None:
        got = identity(raw)
        need(all(type(expected[k]) is type(got[k]) and expected[k] == got[k] for k in got),
             "complete externally fixed three identities")
    return raw

def save_raw(path, raw):
    path = plain(path)
    need(path.parent.is_dir() and not path.exists() and type(raw) is bytes,
         "fresh exact evidence file")
    with path.open("xb") as handle:
        os.chmod(path, 0o600)
        handle.write(raw)
        handle.flush()
        os.fsync(handle.fileno())
    need(whole(path, limit=max(1,len(raw))) == raw, "whole evidence write and stopped readback")
    return dict(path=str(path), **identity(raw))

def save(path, value):
    raw = encoded(value)
    need(len(raw) <= REPORT_LIMIT, "complete actions report bound")
    return save_raw(path, raw)

def module(root, pin, name):
    path = root / pin["path"]
    raw = whole(path, pin, 8 << 20)
    result = types.ModuleType(name)
    result.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result

def setup(repository, input_path, input_sha256):
    root = plain(repository)
    need(root.is_dir() and Path.cwd() == root, "actual workspace cwd")
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
         and sys.flags.isolated == 1 and sys.flags.no_site == 1
         and sys.flags.dont_write_bytecode == 1 and sys.flags.optimize == 0
         and sys.platform == "linux" and os.uname().machine == "x86_64",
         "actual isolated CPython3.12 Linux x86_64")
    path = plain(input_path)
    need(path == root / PREFIX / "workflow-input.json", "fixed actions input location")
    raw = whole(path, limit=8 << 20)
    need(identity(raw)["sha256"] == input_sha256, "external complete actions input SHA")
    W = json.loads(raw)
    need(W["schema"] == SCHEMA and W["fixed"] == FIXED and W["branch_caps"] == CAPS
         and W["supervision_caps"] == SUPERVISION_CAPS
         and W["outer_budget"]["setup_seconds"] == SETUP_SECONDS
         and W["outer_budget"]["acquisition_body_seconds"] == ACQUIRE_SECONDS
         and W["outer_budget"]["post_read_seconds"] == POST_READ_SECONDS
         and W["selection_path"] == SELECTION and W["job"] == JOB, "exact execution bindings")
    rows = W["files"]
    need([p["path"] for p in rows] == sorted({p["path"] for p in rows})
         and len(rows) == W["file_count"]
         and sum(p["bytes"] for p in rows) == W["file_bytes"]
         and sum(p["path"].endswith(".py") for p in rows) == W["python_count"],
         "complete unique execution closure and independent census")
    by_path = {p["path"]: p for p in rows}
    compiled = []
    for pin in rows:
        need(set(pin) == {"path","blob_sha","bytes","sha256"}
             and not Path(pin["path"]).is_absolute() and ".." not in Path(pin["path"]).parts,
             "exact relative runtime descriptor")
        body = whole(root / pin["path"], pin, 8 << 20)
        if pin["path"].endswith(".py"):
            compile(body, str(root / pin["path"]), "exec", dont_inherit=True, optimize=0)
            compiled.append(pin["path"])
    need(by_path[str(Path(__file__).relative_to(root))] == W["programs"]["workflow"],
         "actual complete actions program")
    for pin in FIXED.values():
        need(by_path[pin["path"]] == pin, "every explicit role in the complete input")
    CW = json.loads(whole(root / FIXED["controller_input"]["path"], FIXED["controller_input"]))
    AI = json.loads(whole(root / FIXED["acquisition_input"]["path"], FIXED["acquisition_input"]))
    need(all(by_path[p["path"]] == p for p in CW["files"] + AI["files"]),
         "all frozen controller and acquisition inputs retained")
    need(CW["budget"] == W["budget"] and W["retained_files"] == CW["retained_files"]
         and W["retained_commit"] == CW["retained_commit"]
         and W["retained_tree"] == CW["retained_tree"], "original budgets and complete retained68 contract")
    A = module(root, FIXED["common"], "_portable_actions_common")
    S = module(root, FIXED["acquisition_support"], "_portable_actions_acquisition_support")
    G = module(root, FIXED["producer_checkout"], "_portable_actions_git_source")
    T = module(root, FIXED["supervisor"], "_portable_actions_original_process_tree")
    suffix = os.environ["GITHUB_RUN_ID"] + "-" + os.environ["GITHUB_RUN_ATTEMPT"]
    temp = plain(os.environ["RUNNER_TEMP"])
    paths = dict(actions=temp/(SCOPE+"-"+suffix),
        acquire=temp/("heptatorch-portable-source-acquisition-"+suffix),
        producer=temp/("heptatorch-portable-source-producer-"+suffix),
        retained=temp/("heptatorch-i64-power-portable-retained-"+suffix),
        controller=temp/("heptatorch-i64-power-portable-actual-"+suffix),
        controller_transport=temp/("heptatorch-i64-power-portable-actual-"+suffix+"-transport"),
        profile=temp/("heptatorch-i64-power-integrated-profile-"+suffix),
        oracle=temp/("heptatorch-portable-pytorch-source-"+suffix),
        collector=temp/("heptatorch-i64-power-portable-values-"+suffix),
        preflight=temp/("heptatorch-i64-power-portable-preflight-"+suffix),
        driver=temp/("heptatorch-i64-power-portable-actions-driver-"+suffix),
        emission=temp/("heptatorch-i64-power-portable-emission-"+suffix))
    job = A.consumer_context(root, paths["actions"],dict(consumer_job=JOB,consumer_scope=SCOPE),
                             "read" if paths["actions"].exists() else "run")
    need(len(set(paths.values())) == len(paths)
         and all(p.parent == temp and not p.is_relative_to(root) and not root.is_relative_to(p)
                 for p in paths.values()), "all current run/attempt trees are independent")
    env = dict(BASE3, **{k:os.environ[k] for k in PUBLIC_KEYS})
    return dict(root=root,W=W,CW=CW,AI=AI,A=A,S=S,G=G,T=T,paths=paths,job=job,env=env,
                input=dict(path=str(path),**identity(raw)),compiled=compiled)

def safe_failure(X, error, stage):
    return X["S"].safe_error(error, stage)

def current_selection(X):
    root,A,S,G,P = X["root"],X["A"],X["S"],X["G"],X["paths"]
    path = root / SELECTION
    raw = whole(path,limit=1 << 20)
    request = S.request_value(A,A.decode(raw))
    pin = dict(path=SELECTION,**identity(raw))
    directory=P["actions"]/"current-selection-proof"
    directory.mkdir(mode=0o700)
    git=G.GitProcesses(A,S,directory,"")
    git.forget_secret()
    descriptors=sorted([pin,Wpin(X),X["W"]["programs"]["workflow"]],key=lambda p:p["path"])
    with A.deadline(60,"complete current HEAD selection and actions inputs"):
        proof=A.collect_checkout(git,root,X["job"]["GITHUB_SHA"],descriptors)
        G.process_readback(dict(A=A,custody=A.Custody()),S,directory,git.records)
        verified=A.verify_checkout(A.Custody(),root,X["job"]["GITHUB_SHA"],descriptors,proof,git.records)
    value=dict(schema=SCHEMA+".selection",current_context=X["job"],selection=request,
        selection_fact=dict(path=str(path),**identity(raw)),current_commit_proof=proof,
        current_checkout=verified,actual_processes=git.records,not_a_historical_context=True)
    fact=save(P["actions"]/"selection.json",value)
    return request,dict(path=str(path),**identity(raw)),fact

def Wpin(X):
    return dict(path=PREFIX+"/workflow-input.json",**{k:X["input"][k] for k in ("blob_sha","bytes","sha256")})

def retained(X):
    A,S,G,P=X["A"],X["S"],X["G"],X["paths"]
    directory=P["retained"]
    need(not directory.exists(),"fresh independent retained68 checkout")
    directory.mkdir(mode=0o700)
    report=dict(schema=SCHEMA+".retained",status="FAIL_RETAINED68_CHECKOUT",
        current_context=X["job"],expected_commit=X["W"]["retained_commit"],
        expected_tree=X["W"]["retained_tree"],complete=False,
        source_oracle_qualification=False,native_numeric_qualification=False)
    git=None
    try:
        with A.deadline(600,"complete original retained68 checkout and stopped proof"):
            report["resources"]=S.resources(A,directory,X["CW"]["retained_file_bytes"],memory=False)
            git=G.GitProcesses(A,S,directory,S.token())
            checkout=directory/"checkout"
            rows=sorted(X["W"]["retained_files"],key=lambda p:p["path"])
            need(len(rows)==68 and len({p["path"] for p in rows})==68
                 and sum(p["bytes"] for p in rows)==17070606,"all original68 retained contents")
            with A.deadline(420,"original retained Git fetch and sparse checkout"):
                git.command(["/usr/bin/git","init","--quiet","--object-format=sha1",str(checkout)],directory,30)
                git.command(["/usr/bin/git","remote","add","origin","https://github.com/"+S.REPOSITORY+".git"],checkout,30)
                git.command(["/usr/bin/git","fetch","--filter=blob:none","--no-tags","--depth=1","origin",report["expected_commit"]],checkout,300)
                git.command(["/usr/bin/git","sparse-checkout","init","--no-cone"],checkout,30)
                sparse="".join("/"+p["path"]+"\n" for p in rows).encode()
                git.command(["/usr/bin/git","sparse-checkout","set","--no-cone","--stdin"],checkout,30,sparse)
                git.command(["/usr/bin/git","checkout","--detach","--force",report["expected_commit"]],checkout,300)
            git.forget_secret()
            with A.deadline(120,"whole retained commit tree and all68 files"):
                proof=A.collect_checkout(git,checkout,report["expected_commit"],rows)
                need(proof["root_tree"]==report["expected_tree"],"original retained root tree")
                G.process_readback(dict(A=A,custody=A.Custody()),S,directory,git.records)
                verified=A.verify_checkout(A.Custody(),checkout,report["expected_commit"],rows,proof,git.records)
                need(G.physical_files(A,checkout)==[p["path"] for p in rows],"exact retained68 worktree roster")
                config=whole(checkout/".git/config",limit=1 << 20)
                need(b"AUTHORIZATION" not in config.upper() and b"extraheader" not in config.lower(),
                     "retained Git config contains no credential")
                report.update(status="PASS_COMPLETE_STOPPED_RETAINED68_CHECKOUT",complete=True,
                    retained_root=str(checkout),proof=proof,complete_readback=verified,
                    processes=git.records,local_git_config=dict(path=str(checkout/".git/config"),**identity(config)))
                pin=save(directory/"REPORT.json",report)
                need(json.loads(whole(directory/"REPORT.json",pin))==report,"complete retained report reread")
            return dict(status=report["status"],retained_root=str(checkout),report=pin,
                        source_oracle_qualification=False,native_numeric_qualification=False)
    except BaseException as error:
        if git is not None:
            git.forget_secret()
            report["processes"]=git.records
        report["error"]=safe_failure(X,error,"retained")
        if not (directory/"REPORT.json").exists():
            save(directory/"REPORT.json",report)
        raise


def branch_command(X, role, request):
    root,P=X["root"],X["paths"]
    python=str(Path(sys.executable).resolve())
    if role in ("artifact","producer"):
        pin=FIXED["acquire" if role=="artifact" else "producer_checkout"]
        scope=P["acquire" if role=="artifact" else "producer"]
        ip=FIXED["acquisition_input"]
        return [python,"-I","-S","-B",str(root/pin["path"]),"run",
            "--repository",str(root),"--input",str(root/ip["path"]),"--input-sha256",ip["sha256"],
            "--request",request["path"],"--request-sha256",request["sha256"],"--output",str(scope),
            "--read-output",str(P["actions"]/"readbacks"/(role+".json"))]
    need(role=="retained","fixed third independent preparation branch")
    return [python,"-I","-S","-B",str(root/X["W"]["programs"]["workflow"]["path"]),
            "--mode","retained","--repository",str(root),"--input",X["input"]["path"],
            "--input-sha256",X["input"]["sha256"]]

def parallel_acquisition(X, request, secret):
    parallel_started=time.monotonic()
    P,T=X["paths"],X["T"]
    directory=P["actions"]/"processes"
    directory.mkdir(mode=0o700)
    (P["actions"]/"readbacks").mkdir(mode=0o700)
    selector=selectors.DefaultSelector()
    jobs=[]
    primary=None
    secrets=[secret.encode(),base64.b64encode(("x-access-token:"+secret).encode())]
    try:
        for role in ("artifact","producer","retained"):
            folder=directory/role
            folder.mkdir(mode=0o700)
            argv=branch_command(X,role,request)
            env=dict(X["env"])
            env[TOKEN]=secret
            item=dict(role=role,argv=argv,timeout_seconds=SUPERVISION_CAPS[role],
                original_entry_seconds=CAPS[role],directory=folder,
                started=time.monotonic(),finished=None,child=None,tree=None,stdout=bytearray(),stderr=bytearray(),
                stdout_EOF=False,stderr_EOF=False,timed_out=False,stream_limit_exceeded=False,
                fully_waited=False,forced_cleanup=False)
            jobs.append(item)
            item["child"]=subprocess.Popen(argv,cwd=X["root"],env=env,stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
            env.pop(TOKEN,None)
            item["tree"]=T.ProcessTree(item["child"].pid)
            for name in ("stdout","stderr"):
                pipe=getattr(item["child"],name)
                os.set_blocking(pipe.fileno(),False)
                selector.register(pipe,selectors.EVENT_READ,(item,name))
        secret=None
        while selector.get_map() or any(item["child"].poll() is None for item in jobs):
            now=time.monotonic()
            need(now-parallel_started < 1230,"complete independent preparation supervision window")
            for item in jobs:
                item["tree"].track()
                if item["child"].poll() is not None and item["finished"] is None:
                    item["finished"]=now
                if item["child"].poll() is None and now-item["started"] >= item["timeout_seconds"]:
                    item["timed_out"]=True
                    raise TimeoutError("one original preparation branch reached its fixed cap")
            for key,_ in selector.select(0.05):
                item,name=key.data
                try:
                    block=os.read(key.fd,65536)
                except BlockingIOError:
                    continue
                if not block:
                    item[name+"_EOF"]=True
                    selector.unregister(key.fileobj)
                    key.fileobj.close()
                    continue
                room=STREAM_LIMIT-len(item[name])
                item[name].extend(block[:max(0,room)])
                if len(block)>room:
                    item["stream_limit_exceeded"]=True
                    raise ValueError("complete bounded branch stream exceeded")
        for item in jobs:
            item["child"].wait(timeout=0.1)
            item["finished"]=item["finished"] or time.monotonic()
            item["fully_waited"]=True
    except BaseException as error:
        primary=safe_failure(X,error,"parallel-acquisition")
    finally:
        for item in jobs:
            child,tree=item["child"],item["tree"]
            try:
                if child is not None and tree is None:
                    tree=item["tree"]=T.ProcessTree(child.pid)
                if tree is not None and tree.running():
                    item["forced_cleanup"]=True
                    tree.stop()
                if child is not None:
                    child.wait(timeout=5)
                    item["finished"]=item["finished"] or time.monotonic()
                    item["fully_waited"]=True
            except BaseException as error:
                item["cleanup_error"]=safe_failure(X,error,"branch-stop")
            if child is not None:
                for name in ("stdout","stderr"):
                    pipe=getattr(child,name)
                    if not pipe.closed:
                        try:
                            while True:
                                block=os.read(pipe.fileno(),65536)
                                if not block:
                                    item[name+"_EOF"]=True
                                    break
                                room=STREAM_LIMIT-len(item[name])
                                item[name].extend(block[:max(0,room)])
                                if len(block)>room:
                                    item["stream_limit_exceeded"]=True
                                    break
                        except BlockingIOError:
                            pass
                        finally:
                            pipe.close()
        selector.close()
    records={}
    for item in jobs:
        child,tree=item["child"],item["tree"]
        table=T.process_table()
        tracked=[] if tree is None else [dict(pid=pid,**row) for pid,row in sorted(tree.known.items())]
        stopped=tree is not None and child is not None and any(r["pid"]==child.pid for r in tracked) and all(
            pid not in table or table[pid]["start_ticks"]!=row["start_ticks"]
            or table[pid]["state"] in ("Z","X") for pid,row in tree.known.items())
        rejected=any(s in bytes(item[name]) for s in secrets for name in ("stdout","stderr"))
        if rejected:
            item["stdout"],item["stderr"]=bytearray(),bytearray()
            primary=safe_failure(X,ValueError(),"secret-bearing-branch-output")
        row=dict(schema=SCHEMA+".process",role=item["role"],argv=item["argv"],cwd=str(X["root"]),
            environment_public=X["env"],private_token_transmitted_only_in_child_environment=True,
            secret_environment_saved=False,signed_URL_saved=False,timeout_seconds=item["timeout_seconds"],
            original_entry_seconds=item["original_entry_seconds"],
            pid=None if child is None else child.pid,exit_code=None if child is None else child.returncode,
            fully_waited=item["fully_waited"],stdout_EOF=item["stdout_EOF"],stderr_EOF=item["stderr_EOF"],
            timed_out=item["timed_out"],stream_limit_exceeded=item["stream_limit_exceeded"],
            forced_cleanup=item["forced_cleanup"],all_exact_incarnations_stopped=stopped,
            termination_method="exact-PID-starttime-and-pidfd-signals",tracked_processes=tracked,
            cleanup_errors=[] if tree is None else tree.cleanup_errors,
            terminated_process_groups=[] if tree is None else sorted(tree.terminated_groups),
            secret_output_rejected=rejected,elapsed_seconds=(item["finished"] or time.monotonic())-item["started"],
            complete_original_streams=not rejected and item["stdout_EOF"] and item["stderr_EOF"]
                and not item["stream_limit_exceeded"])
        if "cleanup_error" in item:
            row["cleanup_error"]=item["cleanup_error"]
        for name in ("stdout","stderr"):
            save_raw(item["directory"]/name,bytes(item[name]))
            row[name]=X["A"].Custody().fact(item["directory"]/name,limit=STREAM_LIMIT)
        try:
            row["original_stdout_value"]=json.loads(bytes(item["stdout"]))
        except BaseException:
            row["original_stdout_value"]=None
        row["receipt"]=save(item["directory"]/"process.json",row)
        records[item["role"]]=row
    secrets.clear()
    save(P["actions"]/"parallel-processes.json",
         dict(schema=SCHEMA+".parallel",current_context=X["job"],records=records,primary_failure=primary,
              original_caps=CAPS,supervision_caps=SUPERVISION_CAPS,
              whole_window_seconds=1230,native_numeric_qualification=False))
    need(primary is None and set(records)==set(CAPS),"all three preparation branches fully stopped")
    for role,row in records.items():
        need(row["fully_waited"] and row["all_exact_incarnations_stopped"]
             and row["exit_code"]==0 and row["stderr"]["bytes"]==0
             and row["complete_original_streams"] and not row["timed_out"]
             and not row["forced_cleanup"] and not row["stream_limit_exceeded"]
             and not row["secret_output_rejected"] and row["cleanup_errors"]==[]
             and row["terminated_process_groups"]==[] and "cleanup_error" not in row,
             "clean complete original preparation process: "+role)
    return records

def acquire(X):
    P,A=X["paths"],X["A"]
    started=time.monotonic()
    need(not P["actions"].exists() and all(not P[k].exists() for k in ("acquire","producer","retained")),
         "all acquisition and checkout scopes fresh")
    P["actions"].mkdir(mode=0o700)
    report=dict(schema=SCHEMA+".acquisition",status="FAIL_COMPLETE_PARALLEL_ACQUISITION",
        complete=False,current_context=X["job"],input=X["input"],paths={k:str(v) for k,v in P.items()},
        original_caps=CAPS,supervision_caps=SUPERVISION_CAPS,
        whole_window_seconds=ACQUIRE_SECONDS,source_oracle_qualification=False,
        native_numeric_qualification=False,full_PyTorch_qualification=False,primary_failure=None)
    secret=None
    try:
        with A.deadline(ACQUIRE_SECONDS,"all preparation processes stopped and complete acquisition handoff"):
            secret=X["S"].token()
            report["resources"]=X["S"].resources(A,P["actions"],X["CW"]["retained_file_bytes"])
            request,request_fact,selection=current_selection(X)
            report.update(request=request,request_fact=request_fact,selection=selection)
            branches=parallel_acquisition(X,request_fact,secret)
            secret=None
            with A.deadline(POST_READ_SECONDS,"whole original acquisition reports and handoff"):
                report["processes"]=branches
                verify_processes(X,report)
                expected=dict(artifact="PASS_COMPLETE_STOPPED_ARTIFACT_AND_ORIGIN_ONLY",
                              producer="PASS_COMPLETE_STOPPED_REAL_PRODUCER27_CHECKOUT",
                              retained="PASS_COMPLETE_STOPPED_RETAINED68_CHECKOUT")
                readbacks={}
                for role in ("artifact","producer"):
                    summary=branches[role]["original_stdout_value"]
                    key="acquisition_readback" if role=="artifact" else "checkout_readback"
                    path=P["actions"]/"readbacks"/(role+".json")
                    need(summary["status"]==expected[role] and summary[key]["path"]==str(path),
                         "original successful branch and exact full readback")
                    raw=whole(path,summary[key])
                    value=A.decode(raw)
                    need(value["status"]==expected[role] and value["context"]==X["job"]
                         and value["request"]==request,"whole actual same-job branch readback")
                    readbacks[role]=dict(path=str(path),**identity(raw))
                    report[role+"_summary"]=summary
                original=branches["retained"]["original_stdout_value"]
                need(original["status"]==expected["retained"]
                     and original["retained_root"]==str(P["retained"]/"checkout"),
                     "original retained68 branch success")
                retained_raw=whole(P["retained"]/"REPORT.json",original["report"])
                retained_report=A.decode(retained_raw)
                need(retained_report["complete"] is True and retained_report["current_context"]==X["job"]
                     and retained_report["expected_commit"]==X["W"]["retained_commit"],
                     "whole retained68 stopped report")
                report["retained_summary"]=original
                art=A.decode(whole(readbacks["artifact"]["path"],readbacks["artifact"]))
                prod=A.decode(whole(readbacks["producer"]["path"],readbacks["producer"]))
                need(art["artifact_root"]==str(P["acquire"]/"artifact")
                     and art["artifact_archive"]["path"]==str(P["acquire"]/"artifact.zip")
                     and art["origin"]["path"]==str(P["acquire"]/"origin.json")
                     and prod["producer_checkout"]==str(P["producer"]/"checkout"),
                     "all supplied original acquisition trees have their exact independent paths")
                origin_raw=whole(art["origin"]["path"],art["origin"],64 << 20)
                origin=A.decode(origin_raw)
                need(origin["producer"]["context10"]["GITHUB_SHA"]==request["producer"]["head_sha"]
                     and origin["producer"]["context10"]["GITHUB_RUN_ID"]==str(request["producer"]["run_id"])
                     and origin["producer"]["context10"]["GITHUB_RUN_ATTEMPT"]==str(request["producer"]["run_attempt"]),
                     "real producer context remains historical and matches the selected GitHub run")
                report.update(status="PASS_COMPLETE_PARALLEL_REAL_ACQUISITION",complete=True,
                    readbacks=readbacks,origin=art["origin"],producer_checkout=prod["producer_checkout"],
                    artifact_root=art["artifact_root"],artifact_archive=art["artifact_archive"]["path"],
                    retained_root=original["retained_root"])
    except BaseException as error:
        report.update(status="FAIL_COMPLETE_PARALLEL_ACQUISITION",complete=False,
                      primary_failure=safe_failure(X,error,"acquisition-entry"))
    finally:
        secret=None
        report["elapsed_seconds"]=time.monotonic()-started
        if report["elapsed_seconds"]>=ACQUIRE_SECONDS:
            report.update(status="FAIL_COMPLETE_PARALLEL_ACQUISITION",complete=False)
        with stage_deadline(20,"complete final acquisition report retention"):
            report["report"]=save(P["actions"]/"acquisition.json",report)
    print(json.dumps(dict(status=report["status"],complete=report["complete"],report=report["report"],
        native_numeric_qualification=False),sort_keys=True),flush=True)
    return 0 if report["complete"] else 1

def verify_processes(X, report):
    A,T,P=X["A"],X["T"],X["paths"]
    need(set(report["processes"])==set(CAPS),"exact three stopped preparation processes")
    for role,row in report["processes"].items():
        need(row["role"]==role and row["argv"]==branch_command(X,role,report["request_fact"])
             and row["cwd"]==str(X["root"]) and row["environment_public"]==X["env"]
             and row["timeout_seconds"]==SUPERVISION_CAPS[role]
             and row["original_entry_seconds"]==CAPS[role]
             and row["exit_code"]==0 and row["fully_waited"] is True
             and row["stdout_EOF"] is True and row["stderr_EOF"] is True
             and row["all_exact_incarnations_stopped"] is True
             and row["timed_out"] is False and row["stream_limit_exceeded"] is False
             and row["forced_cleanup"] is False and row["secret_output_rejected"] is False
             and row["complete_original_streams"] is True
             and row["cleanup_errors"]==[] and row["terminated_process_groups"]==[]
             and "cleanup_error" not in row,"original clean complete branch process")
        folder=P["actions"]/"processes"/role
        need(row["receipt"]["path"]==str(folder/"process.json")
             and A.decode(whole(folder/"process.json",row["receipt"]))==
                 {k:v for k,v in row.items() if k!="receipt"},"complete original process receipt")
        for name in ("stdout","stderr"):
            pin=row[name]
            need(pin["path"]==str(folder/name)
                 and A.same(A.Custody().fact(folder/name,pin,STREAM_LIMIT),pin),
                 "whole branch stream and all nine current physical fields")
        need(row["stderr"]["bytes"]==0 and A.decode(whole(folder/"stdout",row["stdout"]))==
             row["original_stdout_value"],"complete original branch stdout without substitution")
        table=T.process_table()
        need(any(p["pid"]==row["pid"] for p in row["tracked_processes"])
             and all(p["pid"] not in table or table[p["pid"]]["start_ticks"]!=p["start_ticks"]
                 or table[p["pid"]]["state"] in ("Z","X") for p in row["tracked_processes"]),
             "all recorded process incarnations remain stopped")

def acquired(X):
    P,A=X["paths"],X["A"]
    report=A.decode(whole(P["actions"]/"acquisition.json"))
    need(report["schema"]==SCHEMA+".acquisition"
         and report["status"]=="PASS_COMPLETE_PARALLEL_REAL_ACQUISITION"
         and report["complete"] is True and report["input"]==X["input"]
         and report["current_context"]==X["job"]
         and report["paths"]=={k:str(v) for k,v in P.items()},"complete same-job acquisition handoff")
    verify_processes(X,report)
    need(set(report["readbacks"])=={"artifact","producer"},"exact two original full readbacks")
    for role,pin in report["readbacks"].items():
        need(role in ("artifact","producer") and pin["path"]==str(P["actions"]/"readbacks"/(role+".json")),
             "exact original independent readback path")
        value=A.decode(whole(pin["path"],pin))
        need(value["context"]==X["job"] and value["request"]==report["request"],"entire original branch readback")
    origin=report["origin"]
    need(origin["path"]==str(P["acquire"]/"origin.json"),"exact acquired origin path")
    whole(origin["path"],origin,64 << 20)
    need(report["producer_checkout"]==str(P["producer"]/"checkout")
         and report["retained_root"]==str(P["retained"]/"checkout")
         and report["artifact_root"]==str(P["acquire"]/"artifact")
         and report["artifact_archive"]==str(P["acquire"]/"artifact.zip"),
         "three independent real producer inputs and original retained checkout")
    return report

def prepare_preflight(X):
    acquired_report=acquired(X)
    F=module(X["root"],FIXED["preflight"],"_portable_actions_original_preflight")
    P=X["paths"]
    ip=FIXED["controller_input"]
    argv=[str(X["root"]/FIXED["preflight"]["path"]),
        "--repository",str(X["root"]),"--input",str(X["root"]/ip["path"]),
        "--input-sha256",ip["sha256"],"--output",str(P["preflight"])]
    for name in ("producer_checkout","retained_root","artifact_root","artifact_archive"):
        argv+=["--"+name.replace("_","-"),acquired_report[name]]
    argv+=["--origin",acquired_report["origin"]["path"],
           "--origin-sha256",acquired_report["origin"]["sha256"]]
    return F,argv

def preflight(X, prepared):
    F,argv=prepared
    before=sys.argv
    try:
        sys.argv=argv
        return F.main()
    finally:
        sys.argv=before

def prepare_execute(X):
    value=acquired(X)
    C=module(X["root"],FIXED["controller"],"_portable_actions_original_controller")
    ip=FIXED["controller_input"]
    XC=C.bootstrap(X["root"],X["root"]/ip["path"],ip["sha256"])
    args=argparse.Namespace(output=str(X["paths"]["controller"]),origin=value["origin"]["path"],
        origin_sha256=value["origin"]["sha256"],producer_checkout=value["producer_checkout"],
        artifact_root=value["artifact_root"],artifact_archive=value["artifact_archive"],
        retained_root=value["retained_root"])
    need(TOKEN not in os.environ,"no acquisition secret in preparation or ordinary numerical parents")
    return C,XC,args

def execute(X, prepared):
    C,XC,args=prepared
    return C.execute_controller(XC,args)

def emit_priority(E,directory,roles,output,priorities):
    need(type(priorities) is list and len(set(priorities)) == len(priorities)
         and set(priorities) <= {role for role,name in roles}, "fixed priority roles")
    entries=[]
    for role,name in roles:
        path=directory/name
        if not path.exists() and not path.is_symlink():
            line=E.packet("MISSING",dict(role=role,path=str(path),complete_file_retained=False))
            entries.append(dict(role=role,mode="missing",fact=None,index=line,complete=None,selected=line))
            continue
        raw,fact=E.read_complete(path)
        index=E.packet("INDEX_ONLY",dict(role=role,fact=fact,
            complete_local_file_retained=True,complete_file_read=True,partial_payload_emitted=False,
            reason="complete file retained; full console payload exceeds the available bounded budget",
            console_bytes_limit=E.LIMIT))
        complete=None
        if raw is not None:
            parts=[raw[i:i+24576] for i in range(0,len(raw),24576)] or [b""]
            lines=[E.packet("COMPLETE",dict(role=role,identity=fact["identity"],parts=len(parts)))]
            for ordinal,part in enumerate(parts):
                lines.append(E.packet("PART",dict(role=role,index=ordinal,bytes=len(part),
                    sha256=hashlib.sha256(part).hexdigest(),base64=base64.b64encode(part).decode("ascii"))))
            complete=b"".join(lines)
        entries.append(dict(role=role,mode="index-only",fact=fact,index=index,
                            complete=complete,selected=index))
    used=sum(len(row["index"]) for row in entries)
    assert used<=E.LIMIT
    # Reserve every complete index first; ordered failure and case roles receive payload first.
    candidates=sorted((row for row in entries if row["complete"] is not None),
                      key=lambda row:(priorities.index(row["role"]) if row["role"] in priorities else len(priorities),
                                      len(row["complete"])-len(row["index"]),row["role"]))
    for row in candidates:
        extra=len(row["complete"])-len(row["index"])
        if used+extra<=E.LIMIT:
            used+=extra
            row["mode"]="complete"
            row["selected"]=row["complete"]
    actual=0
    for row in entries:
        actual+=len(row["selected"])
        assert actual<=E.LIMIT
        assert output.write(row["selected"])==len(row["selected"])
    output.flush()
    assert actual==used
    return dict(schema="heptatorch.public4019-reductions.bounded-full-file-console-index.v1",
        status="COMPLETE_FILES_RETAINED_WITH_BOUNDED_CONSOLE",console_bytes_limit=E.LIMIT,
        actual_console_bytes=actual,partial_JSON_payload_emitted=False,
        entries=[dict(role=row["role"],mode=row["mode"],complete_file_fact=row["fact"])
                 for row in entries])




def project_cases(X):
    P,A=X["paths"],X["A"]
    target=P["emission"]/"cases"
    target.mkdir(mode=0o700)
    native_path=P["collector"]/"native/REPORT.json"
    if not native_path.exists():
        return dict(schema=SCHEMA+".case-projection",complete_native_cases=0,
                    original_native_report_absent=True,qualification=False,files=[])
    native_raw=whole(native_path,limit=64 << 20)
    native=A.decode(native_raw)
    native_pin=dict(path=str(native_path),**identity(native_raw))
    cases=A.decode(whole(X["root"]/FIXED["cases"]["path"],FIXED["cases"]))
    declared=cases["cases"]
    files=[]
    rows=native.get("cases",[])
    need(type(rows) is list and len(rows)<=37,"existing finite original complete-case roster")
    for index,pin in enumerate(rows):
        expected=declared[index]
        name="cases/"+expected["id"]+".json"
        need(pin["path"]==name,"fixed existing native case order")
        case_path=P["collector"]/"native"/name
        case_raw=whole(case_path,pin,64 << 20)
        case=A.decode(case_raw)
        need(case["input"]==expected and type(case["record_first"]) is int
             and case["record_first"]==index*3 and case["record_end"]==index*3+3
             and len(native["records"])>=case["record_end"],"complete original three-form case interval")
        records=native["records"][case["record_first"]:case["record_end"]]
        need([r["route"]["method"] for r in records]==["method","function","operator"]
             and all(r["route"]["case_id"]==expected["id"] for r in records),
             "existing records bind the original three public forms")
        value=dict(schema=SCHEMA+".complete-case-evidence",source_report=native_pin,
            source_case=dict(path=str(case_path),**identity(case_raw)),original_case=case,
            original_records=records,projection_only=True,new_numeric_qualification=False)
        files.append(save(target/(expected["id"]+".json"),value))
    return dict(schema=SCHEMA+".case-projection",source_report=native_pin,
                source_status=native["status"],complete_native_cases=len(files),
                qualification=False,files=files,original_report_and_cases_unmodified=True)

def emit(X):
    P,A=X["paths"],X["A"]
    need(not P["emission"].exists(),"fresh independent bounded emission evidence")
    P["emission"].mkdir(mode=0o700)
    E=module(X["root"],FIXED["emitter"],"_portable_actions_original_emitter")
    E.controls(P["emission"])
    try:
        projection=project_cases(X)
        save(P["emission"]/"complete-case-index.json",projection)
    except BaseException as error:
        save(P["emission"]/"projection-failure.json",safe_failure(X,error,"case-evidence-projection"))
    pairs=[]
    for item in X["W"]["emission"]["roles"]:
        need(set(item)=={"role","root","relative"} and item["root"] in P,
             "fixed complete emission role descriptor")
        path=P[item["root"]]/A.relative(item["relative"])
        need(path.is_relative_to(P[item["root"]]),"ordinary output role stays in its exact scope")
        pairs.append((item["role"],path.relative_to(P["emission"].parent).as_posix()))
    need(len(pairs)==X["W"]["emission"]["role_count"]
         and len({r for r,p in pairs})==len(pairs),"exact unique complete output roles")
    priorities=X["W"]["emission"]["priorities"]
    index=emit_priority(E,P["emission"].parent,pairs,sys.stdout.buffer,priorities)
    save(P["emission"]/"console-index.json",index)
    return 0

def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--mode",choices=("acquire","retained","preflight","execute","emit"),required=True)
    for name in ("repository","input","input-sha256"):
        parser.add_argument("--"+name,required=True)
    args=parser.parse_args()
    def interrupted(signum,frame):
        raise InterruptedError("ordinary pipeline received "+signal.Signals(signum).name)
    signal.signal(signal.SIGTERM,interrupted)
    signal.signal(signal.SIGINT,interrupted)
    X=None
    try:
        prepared=None
        with stage_deadline(SETUP_SECONDS,"complete fixed wrapper and original entry preparation"):
            X=setup(args.repository,args.input,args.input_sha256)
            if args.mode=="execute":
                prepared=prepare_execute(X)
            elif args.mode=="preflight":
                prepared=prepare_preflight(X)
        if args.mode=="acquire":
            return acquire(X)
        if args.mode=="retained":
            result=retained(X)
            print(json.dumps(result,sort_keys=True),flush=True)
            return 0
        need(TOKEN not in os.environ,"acquisition token is absent from later ordinary stages")
        if args.mode=="preflight":
            return preflight(X,prepared)
        if args.mode=="execute":
            return execute(X,prepared)
        return emit(X)
    except BaseException as error:
        failure=dict(schema=SCHEMA+".entry-failure",mode=args.mode,type=type(error).__name__,
            message="entry failed; complete nonsecret stage evidence remains retained",
            secret_or_signed_URL_saved=False,native_numeric_qualification=False,
            full_PyTorch_qualification=False)
        if X is not None and X["paths"]["driver"].is_dir():
            path=X["paths"]["driver"]/(args.mode+"-failure.json")
            if not path.exists():
                save(path,failure)
        if args.mode!="emit":
            print(json.dumps(failure,sort_keys=True),flush=True)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
