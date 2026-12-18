#!/usr/bin/env python3
"""Finite source/deployment controls; no compiler, application image or Torch."""
import argparse, copy, gzip, hashlib, importlib.util, io, json, os
from pathlib import Path
import stat, subprocess, sys, tarfile, traceback, zlib
LOCK = "9ab6a2c357bd93f1a66e4588bde789b0ed0edddaa3eed8ddd401cd6a1c7eab76"
PACKAGE = "tools/ci/portable_training3478_cold_v1"
def need(v,m):
    if not v:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def encoded(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def write(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb")as f:f.write(b)
    p.chmod(0o644);need(p.read_bytes()==b,"whole control original")
def load(p,name):
    m=importlib.util.module_from_spec(importlib.util.spec_from_file_location(name,p))
    exec(compile(p.read_bytes(),str(p),"exec",dont_inherit=True,optimize=0),m.__dict__)
    return m
def pack(rows):
    out=io.BytesIO()
    with tarfile.open(fileobj=out,mode="w",format=tarfile.USTAR_FORMAT)as t:
        for name,body,mode,kind,link in rows:
            h=tarfile.TarInfo(name);h.mode=mode;h.uid=h.gid=h.mtime=0
            h.type=kind;h.linkname=link;h.size=len(body)if kind==tarfile.REGTYPE else 0
            t.addfile(h,io.BytesIO(body)if h.size else None)
    return gzip.compress(out.getvalue(),compresslevel=1,mtime=0)
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    for n in("repository","capsule","restored","output"):p.add_argument("--"+n,type=Path,required=True)
    p.add_argument("--expected-capsule-sha256",required=True)
    a=p.parse_args();out=a.output;out.mkdir()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"source isolation")
    deployment=load(a.repository/PACKAGE/"deployment.py","control_deployment")
    pipeline=deployment.bootstrap(a.repository,LOCK)
    _,input_before=pipeline.verify_inputs(a.repository,LOCK)
    full=a.capsule.read_bytes();capsule_sha=a.expected_capsule_sha256
    need(pin(full)["sha256"]==capsule_sha,"fixed whole actual capsule")
    rows=[]
    with tarfile.open(fileobj=io.BytesIO(gzip.decompress(full)),mode="r:")as t:
        for m in t.getmembers():rows.append((m.name,t.extractfile(m).read(),m.mode,m.type,m.linkname))
    positives=[];rejected=[];spawn_events=[]
    allowed_code={
        "import sys; sys.stdout.buffer.write(b'complete-control-output\\n')",
        "import sys; sys.stderr.buffer.write(b'explicit-control-stderr\\n')",
        "import sys; sys.stdout.buffer.write(b'explicit-control-failure\\n'); sys.exit(7)",
        "import time; time.sleep(10)"}
    def audit(event,args):
        if event=="subprocess.Popen":
            exe,argv,cwd,env=args
            if exe=="/portable3478-deliberately-absent-control-executable":need(argv==[exe],"explicit real spawn failure only")
            else:need(exe==sys.executable and argv[:4]==[sys.executable,"-I","-S","-B"]and len(argv)==6 and argv[4]=="-c"and argv[5]in allowed_code,"four fixed ordinary Python control children only")
            spawn_events.append({"executable":exe,"argv":list(argv),"cwd":str(cwd)})
        need(not event.startswith("socket.")and event not in("os.system","pty.spawn"),"no network or alternate execution")
    sys.addaudithook(audit)
    def good(name,fn):
        value=fn();positives.append({"name":name,"status":"PASS","result":value})
    def bad(name,fn):
        try:fn()
        except (AssertionError,ValueError,KeyError,TypeError,OSError,RuntimeError,tarfile.TarError,EOFError,UnicodeError,zlib.error)as e:
            rejected.append({"name":name,"status":"REJECTED","exception":type(e).__name__,"message":str(e)})
        else:raise AssertionError("control accepted "+name)
    def validate_original():
        vals,manifest,report=deployment.validate(a.capsule,capsule_sha,LOCK)
        need(len(vals)==25 and report["files"]==25 and report["gzip_crc_and_exact_EOF"],"whole deployment source population")
        return report
    good("complete_fixed_25_file_capsule",validate_original)
    def restored():
        _,old=pipeline.verify_inputs(a.repository,LOCK);_,new=pipeline.verify_inputs(a.restored/"repository",LOCK)
        need(set(old)==set(new),"entire source set")
        for n in old:
            need(all(old[n][k]==new[n][k]for k in("bytes","sha256","mode")),"all source bytes and modes")
            need((old[n]["physical_identity"]["st_dev"],old[n]["physical_identity"]["st_ino"])!=(new[n]["physical_identity"]["st_dev"],new[n]["physical_identity"]["st_ino"]),"new independent inode for every source")
        report=pipeline.run(a.restored/"repository",out/"restored-input-check",LOCK,True)
        need(report["status"]=="PASS_COMPLETE_FIXED_INPUTS_ONLY"and not report["compiler_executed"],"actual restored source preflight")
        return {"files":len(old),"all_independent_inodes":True,"preflight":report}
    good("complete_restored_source_identity_and_real_check_only",restored)
    def original_bounds():
        want={"source-materialization":1200,"cold-a":7200,"bind-a":1200,"cold-b":7200,"bind-b":1200,"pair":1800}
        need(pipeline.DEADLINES==want and (pipeline.INITIAL_FREE,pipeline.DISK_FLOOR)==(21*(1<<30),20*(1<<30)),"all finite deadlines and disk floors")
        need(not pipeline.same({"n":True},{"n":1}),"strict JSON scalar")
        return {"deadlines":want,"initial":pipeline.INITIAL_FREE,"running":pipeline.DISK_FLOOR,"strict_scalar_types":True}
    good("original_resource_bounds_and_strict_types",original_bounds)
    bad("wrong_complete_capsule_pin",lambda:deployment.validate(a.capsule,"0"*64,LOCK))
    bad("wrong_caller_source_lock",lambda:deployment.validate(a.capsule,capsule_sha,"0"*64))
    bad("wrong_controller_lock",lambda:pipeline.verify_inputs(a.repository,"0"*64))
    bad("existing_deployment_root",lambda:deployment.restore(a.capsule,a.restored,capsule_sha,LOCK,False))
    bad("noncanonical_relative_output",lambda:deployment.restore(a.capsule,Path("relative-output"),capsule_sha,LOCK,False))
    def invalid(name,packed):
        path=out/"malformed-capsules"/(name+".tar.gz");write(path,packed)
        bad(name,lambda:deployment.validate(path,pin(packed)["sha256"],LOCK))
    corrupted=bytearray(full);corrupted[-8]^=1
    invalid("corrupt_crc_with_refreshed_outer_sha",bytes(corrupted))
    invalid("truncated_gzip_with_refreshed_outer_sha",full[:-1])
    invalid("trailing_non_gzip_bytes",full+b"unconsumed")
    invalid("concatenated_second_gzip",full+gzip.compress(b"second"))
    invalid("bounded_gzip_expansion",gzip.compress(b"0"*(deployment.MAX_CAPSULE_BYTES+1),compresslevel=1))
    manifest_index=next(i for i,r in enumerate(rows)if r[0]=="deployment-manifest.json")
    run_index=next(i for i,r in enumerate(rows)if r[0]==PACKAGE+"/run.py")
    def changed(mutator):
        r=copy.deepcopy(rows);mutator(r);return pack(r)
    invalid("missing_complete_source_member",changed(lambda r:r.pop(run_index)))
    invalid("extra_complete_source_member",changed(lambda r:r.append(("extra.py",b"extra",0o644,tarfile.REGTYPE,""))))
    invalid("duplicate_member",changed(lambda r:r.append(r[run_index])))
    def update_manifest(r,fn):
        name,body,mode,kind,link=r[manifest_index];m=json.loads(body);fn(m)
        r[manifest_index]=(name,encoded(m),mode,kind,link)
    def path_escape(r):
        old=r[run_index];r[run_index]=("../escape.py",*old[1:])
        update_manifest(r,lambda m:m["files"].__setitem__("../escape.py",m["files"].pop(old[0])))
    invalid("parent_path_escape",changed(path_escape))
    def absolute(r):
        old=r[run_index];r[run_index]=("/escape.py",*old[1:])
        update_manifest(r,lambda m:m["files"].__setitem__("/escape.py",m["files"].pop(old[0])))
    invalid("absolute_member_path",changed(absolute))
    invalid("symlink_source_member",changed(lambda r:r.__setitem__(run_index,(r[run_index][0],b"",0o644,tarfile.SYMTYPE,"outside"))))
    invalid("hardlink_source_member",changed(lambda r:r.__setitem__(run_index,(r[run_index][0],b"",0o644,tarfile.LNKTYPE,r[0][0]))))
    invalid("directory_source_member",changed(lambda r:r.__setitem__(run_index,(r[run_index][0],b"",0o644,tarfile.DIRTYPE,""))))
    invalid("changed_source_bytes",changed(lambda r:r.__setitem__(run_index,(r[run_index][0],r[run_index][1]+b"#changed\n",*r[run_index][2:]))))
    def refreshed_source(r):
        row=r[run_index];body=row[1]+b"# refreshed manifest but old whole lock\n"
        r[run_index]=(row[0],body,*row[2:])
        update_manifest(r,lambda m:m["files"].__setitem__(row[0],{**pin(body),"mode":row[2]}))
    invalid("changed_source_with_refreshed_manifest",changed(refreshed_source))
    def refreshed_mode(r):
        row=r[run_index];r[run_index]=(row[0],row[1],0o600,*row[3:])
        update_manifest(r,lambda m:m["files"][row[0]].__setitem__("mode",0o600))
    invalid("changed_mode_with_refreshed_manifest",changed(refreshed_mode))
    def false_scope(r):update_manifest(r,lambda m:m.__setitem__("profile","HISTORICAL_PHYSICAL_PARENT_PASS"))
    invalid("false_historical_profile",changed(false_scope))
    bad("relative_path_traversal",lambda:pipeline.relative("a/../b"))
    bad("duplicate_json_key",lambda:pipeline.parse(b'{"x":1,"x":2}'))
    bad("nonfinite_json",lambda:pipeline.parse(b'{"x":NaN}'))
    bad("boolean_stage_deadline",lambda:pipeline.stage(out/"bad-deadline",[sys.executable],True))
    target=out/"ordinary.txt";write(target,b"ordinary whole source")
    link=out/"symlink.txt";link.symlink_to(target)
    bad("physical_symlink",lambda:pipeline.read(link))
    hard=out/"hardlink.txt";os.link(target,hard)
    bad("physical_hardlink",lambda:pipeline.read(hard))
    def child(name,code,timeout=10):
        return pipeline.stage(out/"actual-python-children"/name,[sys.executable,"-I","-S","-B","-c",code],timeout)
    good("actual_clean_python_child",lambda:child("clean",next(x for x in allowed_code if "complete-control-output"in x)))
    bad("actual_stderr_python_child",lambda:child("stderr",next(x for x in allowed_code if "explicit-control-stderr"in x)))
    bad("actual_nonzero_python_child",lambda:child("exit7",next(x for x in allowed_code if "sys.exit(7)"in x)))
    bad("actual_timed_out_python_child",lambda:child("timeout","import time; time.sleep(10)",1))
    bad("actual_spawn_failure",lambda:pipeline.stage(out/"actual-python-children/spawn-failure",["/portable3478-deliberately-absent-control-executable"],10))
    def receipts():
        root=out/"actual-python-children"
        for name,exitcode,err,timed in(("clean",0,False,False),("stderr",0,True,False),("exit7",7,False,False),("timeout",-9,False,True)):
            request=json.loads((root/name/"request.json").read_bytes())
            terminal=json.loads((root/name/"terminal.json").read_bytes())
            need(terminal["argv"]==request["argv"]and terminal["exit_code"]==exitcode and terminal["timed_out"]is timed,"actual complete status")
            for stream in("stdout","stderr"):
                raw=(root/name/stream).read_bytes()
                need(terminal[stream]==pin(raw)and terminal[stream+"_EOF"]is True,"actual complete dual streams")
            need(bool((root/name/"stderr").read_bytes())is err,"original stderr boundary")
        failed=json.loads((root/"spawn-failure/failure.json").read_bytes())
        need(failed["pid"]is None and failed["observed_exit_code"]is None and failed["complete_terminal_available"]is False and failed["stdout_EOF"]is False and failed["stderr_EOF"]is False,"real spawn failure is not an invented zero exit/EOF")
        return {"actual_started_python_children":4,"real_spawn_failures":1,"all_raw_stdout_stderr_and_request_receipts_retained":True}
    good("all_real_failure_receipts_preserved",receipts)
    def cleanup_control(name,kill_kind,final_stdout,final_stderr,poll_value):
        directory=out/"injected-cleanup-controls"/name
        argv=[sys.executable,"-I","-S","-B","-c","INJECTED_NO_PROCESS_CREATED"]
        calls=[];signals=[]
        class FakeChild:
            pid=987654321
            returncode=poll_value
            def communicate(self,timeout):
                calls.append(timeout)
                if len(calls)==1:raise subprocess.TimeoutExpired(argv,timeout,output=b"initial-out",stderr=b"initial-err")
                raise subprocess.TimeoutExpired(argv,timeout,output=final_stdout,stderr=final_stderr)
            def poll(self):return poll_value
        class ProcessProxy:
            TimeoutExpired=subprocess.TimeoutExpired
            PIPE=subprocess.PIPE
            DEVNULL=subprocess.DEVNULL
            def Popen(self,*args,**kwargs):
                need(args==(argv,)and kwargs["start_new_session"]is True,"exact synthetic constructor call")
                return FakeChild()
        class OSProxy:
            def __getattr__(self,n):return getattr(os,n)
            def killpg(self,pid,sig):
                signals.append({"pid":pid,"signal":int(sig)})
                if kill_kind=="absent":raise ProcessLookupError("injected process group already absent")
                if kill_kind=="error":raise OSError(1,"injected signal delivery failure")
        original_process=pipeline.subprocess;original_os=pipeline.os
        try:
            pipeline.subprocess=ProcessProxy();pipeline.os=OSProxy()
            bad("injected_bounded_cleanup_"+name,lambda:pipeline.stage(directory,argv,7))
        finally:
            pipeline.subprocess=original_process;pipeline.os=original_os
        terminal=json.loads((directory/"terminal.json").read_bytes())
        failure=json.loads((directory/"failure.json").read_bytes())
        need(calls==[7,15]and len(signals)==1,"one finite cleanup; no retry loop")
        need(terminal["exit_code"]is poll_value and terminal["stdout_EOF"]is False and terminal["stderr_EOF"]is False and terminal["complete_terminal"]is False and terminal["output_prefixes_only"]is True,"unknown EOF never upgraded by observed exit")
        need(failure["complete_terminal_available"]is False and failure["terminal_record_available"]is True and failure["stdout_EOF"]is False and failure["stderr_EOF"]is False,"failure preserves incomplete terminal")
        need((directory/"initial-timeout.stdout").read_bytes()==b"initial-out"and(directory/"initial-timeout.stderr").read_bytes()==b"initial-err","entire first timeout prefix retained")
        need((directory/"cleanup-timeout.stdout").read_bytes()==(b""if final_stdout is None else final_stdout),"entire second stdout prefix retained")
        need((directory/"cleanup-timeout.stderr").read_bytes()==(b""if final_stderr is None else final_stderr),"entire second stderr prefix retained")
        need((directory/"stdout").read_bytes()==(b"initial-out"if final_stdout is None else final_stdout),"latest supplied stdout; no doubled concatenation")
        need((directory/"stderr").read_bytes()==(b"initial-err"if final_stderr is None else final_stderr),"latest supplied stderr; absent prefix preserves previous")
        need(terminal["cleanup"]["finished"]is False and terminal["cleanup"]["bounded_communicate_seconds"]==15,"incomplete bounded cleanup")
        return {"scope":"EXPLICIT_INJECTION_NO_CHILD_CREATED","communicate_deadlines":calls,"signals":signals,"terminal":terminal,"failure":failure}
    for args in(
        ("signal_sent", "sent",b"initial-out-tail",b"initial-err-tail",None),
        ("group_absent_missing_prefix","absent",None,None,0),
        ("signal_error_changed_prefix","error",b"changed-out",b"changed-err",None)):
        good("complete_partial_stream_preservation_"+args[0],lambda args=args:cleanup_control(*args))
    need(len(spawn_events)==5,"four actual child spawns and one actual spawn failure")
    need(pipeline.same(input_before,pipeline.verify_inputs(a.repository,LOCK)[1]),"all fixed source inputs unchanged")
    result={"schema":"heptatorch.portable3478.controller-source-controls.v1","status":"PASS_COMPLETE_CONTROLLER_SOURCE_AND_DEPLOYMENT_CONTROLS_ONLY","scope":"SOURCE_ONLY_WITH_FOUR_ORDINARY_PYTHON_CONTROL_CHILDREN","positive_count":len(positives),"rejection_count":len(rejected),"positive":positives,"rejected":rejected,"actual_spawn_requests":spawn_events,"actual_started_python_children":4,"actual_spawn_failures":1,"explicit_injected_cleanup_scenarios":3,"HIA_compiler_processes":0,"native_application_processes":0,"Torch_processes":0,"complete_cold_or_numeric_qualification":False,"controller_inputs_sha256":LOCK,"capsule":pin(full),"all_fixed_source_inputs_unchanged":True}
    write(out/"report.json",encoded(result))
    print(json.dumps({k:result[k]for k in("status","positive_count","rejection_count","actual_started_python_children","actual_spawn_failures","explicit_injected_cleanup_scenarios")},sort_keys=True),flush=True)
if __name__=="__main__":main()
