"""Run one complete original3043 population against a genuine same-run CI image."""
import argparse,ast,base64,collections,ctypes,hashlib,json,lzma,os,signal,stat,subprocess,sys,time,traceback,types
from pathlib import Path

ORIGIN="new-independent-CI-execution"
FROZEN_IDENTITY={'bytes': 7528, 'sha256': '8acaf1810c31feaa5b30f1bfc505d0f0500e3e13f34dc12a4cd9db2d1bf7b5d2'}
PHYSICAL=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
RESOURCES={"worker_timeout_seconds":1200,"outer_timeout_seconds":1300,
           "memory_max_bytes":4294967296,"nice":0,"cpu_quota":None,
           "native_session_timeout_seconds":30,"replay_session_timeout_seconds":10}
TAIL_ANCHOR=b'\nreference_code=read(q["fixed_reference_controller"]).decode();comparer_code=read(q["strict_comparer"]).decode()\n'
START_ANCHOR=b'\nraw=sys.stdin.buffer.read();q=json.loads(raw);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);put(O/"REQUEST.raw.json",raw)\n'
TAIL_PIN={"bytes":9567,"sha256":"fca398ce467827a70d2b856e45bd51cd2f27b82192eb85919c0f834837208de5"}
WORKER_PREFIX=b'''raw=sys.stdin.buffer.read();q=json.loads(raw)
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
assert read(q["worker"])==Path(__file__).read_bytes()
bridge=types.ModuleType("_original3043_same_run_ci_bridge");bridge.__file__=q["bridge"]["path"]
exec(compile(read(q["bridge"]),bridge.__file__,"exec",dont_inherit=True,optimize=0),bridge.__dict__)
globals().update(bridge.prepare_worker(q,read,authority,Path(__file__).read_bytes()))
O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);put(O/"REQUEST.raw.json",raw)
put(O/"CI_EXECUTION_BINDING.json",ci_execution_binding)
'''
watch={}
def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def enc(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def unique(items):
    result={}
    for key,value in items:
        need(key not in result,"duplicate JSON key")
        result[key]=value
    return result
def parse(raw):
    def constant(value):raise ValueError("nonfinite JSON token: "+value)
    return json.loads(raw,object_pairs_hook=unique,parse_constant=constant)
def ident(row):
    return {key:row[key]for key in("bytes","sha256")}
def clean(value):
    path=Path(value)
    need(path.is_absolute()and str(path)==os.path.abspath(path)
         and not any(p.is_symlink()for p in(path,*path.parents)),
         "ordinary absolute input or output path")
    return path
def read(row):
    need(type(row)is dict and set(row)=={"path","bytes","sha256"},"exact complete input row")
    path=clean(row["path"]);before=path.lstat()
    need(stat.S_ISREG(before.st_mode)and before.st_nlink==1,"ordinary single-link input")
    physical={k:str(getattr(before,k))for k in PHYSICAL}
    with path.open("rb")as stream:
        need(physical=={k:str(getattr(os.fstat(stream.fileno()),k))for k in PHYSICAL},"input descriptor identity")
        raw=stream.read()
        need(physical=={k:str(getattr(os.fstat(stream.fileno()),k))for k in PHYSICAL},"complete descriptor stable")
    need(physical=={k:str(getattr(path.lstat(),k))for k in PHYSICAL}
         and pin(raw)==ident(row),"complete original bytes and final path identity")
    record={"row":row,"physical":physical}
    need(row["path"]not in watch or watch[row["path"]]==record,"same input across every read")
    watch[row["path"]]=record
    return raw
def observe(path):
    path=clean(path);before=path.lstat()
    need(stat.S_ISREG(before.st_mode)and before.st_nlink==1,"ordinary observation")
    physical=tuple(getattr(before,k)for k in PHYSICAL);raw=path.read_bytes()
    need(physical==tuple(getattr(path.lstat(),k)for k in PHYSICAL),"whole observation stable")
    row={"path":str(path),**pin(raw)}
    need(read(row)==raw,"whole observation and pinned descriptor read equal")
    return row,raw
def put(path,raw):
    path=clean(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb")as stream:
        stream.write(raw);stream.flush();os.fsync(stream.fileno())
    row={"path":str(path),**pin(raw)}
    need(read(row)==raw,"complete create-only output")
    return row
def finish_watch():
    for value in list(watch.values()):read(value["row"])
def repo_row(root,row):
    name=row["path"]
    need(type(name)is str and name and not name.startswith("/")
         and all(p not in("",".","..")for p in name.split("/")),"fixed repository-relative path")
    return {"path":str(clean(Path(root)/name)),**ident(row)}
def fixed_files(root,F,take):
    rows={name:repo_row(root,row)for name,row in F["original"].items()}
    values={name:take(row)for name,row in rows.items()}
    return rows,values
def load_frozen(root,take):
    row={"path":str(clean(Path(root)/"tests/current110_capacity_souget_physical_u8_bulk_io/FROZEN_INPUTS.json")),**FROZEN_IDENTITY}
    F=parse(take(row))
    need(F["schema"]=="heptatorch.current110.original3043.frozen-inputs.v1"
         and F["population"]==3043 and F["batch_size"]==128 and F["batches"]==24
         and F["children"]==48 and F["resources"]==RESOURCES,"entire original population and budgets")
    return F,row
def definitions(raw):
    lines=raw.decode().splitlines(keepends=True)
    return {n.name:"".join(lines[n.lineno-1:n.end_lineno]).encode()
            for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def make_worker(original,published,previous):
    need(original.count(START_ANCHOR)==original.count(TAIL_ANCHOR)==1,"unique entire original admission span")
    start=original.index(START_ANCHOR)+1;stop=original.index(TAIL_ANCHOR)+1
    result=original[:start]+WORKER_PREFIX+original[stop:]
    olddefs,newdefs,prior=definitions(original),definitions(result),definitions(published)
    need(len(olddefs)==13 and olddefs==newdefs==prior,"all thirteen original functions and classes byte-identical")
    tail=original[stop:]
    need(pin(tail)==TAIL_PIN and result[result.index(TAIL_ANCHOR)+1:]==tail
         and published[published.index(TAIL_ANCHOR)+1:]==tail,
         "whole9567 original observation comparison Owner replay and terminal tail")
    previous_defs=definitions(previous)
    for name in("terminal","replay","release_since","open_batch","close_batch"):
        need(previous_defs[name]==olddefs[name],"original rankn Owner helper unchanged")
    before=original[start:stop];after=WORKER_PREFIX
    need(result[start:start+len(after)]==after and
         result[:start]+before+result[start+len(after):]==original,"entire controller exact reverse")
    return result,{"schema":"heptatorch.current110.original3043.controller-relation.v1",
        "before":pin(original),"after":pin(result),"whole_before_utf8":original.decode(),
        "whole_after_utf8":result.decode(),"edits":[{"offset":start,"before_utf8":before.decode(),"after_utf8":after.decode()}],
        "all13_definition_bytes_equal":True,"whole_original_tail":TAIL_PIN,
        "all5_original_rankn_Owner_definitions_equal":True,
        "historical_SOURCE_and_original32_qualification_inherited":False,
        "complete_forward_equal":True,"complete_reverse_equal":True}
def decode_xz(packed,packed_pin,decoded_pin):
    need(pin(packed)==packed_pin,"complete original compressed identity")
    decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=256<<20)
    raw=decoder.decompress(packed,max_length=decoded_pin["bytes"]+1)
    need(decoder.eof and not decoder.unused_data and len(raw)==decoded_pin["bytes"]
         and pin(raw)==decoded_pin,"one bounded exact original XZ stream")
    need(raw.decode("utf-8").encode("utf-8")==raw,"whole original UTF8 round trip")
    return raw
def decoded_reference(F,values):
    packed=b"".join(base64.b64decode(values[name],validate=True)for name in F["plan_parts"])
    plan_raw=decode_xz(packed,F["plan_xz"],F["plan_decoded"])
    request=parse(values["reference_restore"])
    need(request["schema"]==F["reference_restore_schema"]and request["ready"]is True,
         "whole previously executed reference restoration request")
    packed=base64.b64decode(request["original_xz_base64"],validate=True)
    expected_raw=decode_xz(packed,F["reference_xz"],F["reference_decoded"])
    plan=parse(plan_raw);expected=parse(expected_raw)
    validate_population(plan,expected,F)
    return plan_raw,expected_raw
def validate_population(plan,expected,F):
    need(plan["schema"]==F["plan_schema"]and plan["counts"]==F["counts"]
         and pin(enc(plan["scope"]))==F["scope_canonical_identity"],
         "entire original plan shape groups and scope")
    need(type(plan["cases"])is list and type(expected)is list
         and len(plan["cases"])==len(expected)==3043
         and [c["id"]for c in plan["cases"]]==[r["case_id"]for r in expected]==list(range(3043)),
         "all3043 original cases and observations in original order")
    need(dict(collections.Counter(c["group"]for c in plan["cases"]))==F["counts"]["groups"],
         "all original case groups retained")
def load_admission(row,take):
    raw=take(row);module=types.ModuleType("_original3043_real_ci_admission");module.__file__=row["path"]
    module.__dict__.update(need=need,pin=pin,enc=enc,parse=parse,Path=Path)
    exec(compile(raw,row["path"],"exec",dont_inherit=True,optimize=0),module.__dict__)
    return module
def historical_reference(F,rows,values,take,authority):
    recorded=parse(values["recorded_request"]);reference=parse(values["reference_report"])
    old=recorded["reference_authority"];mapped=dict(old)
    mapped["six"]={name:rows["reference_process/"+name]for name in old["six"]}
    need(set(mapped["six"])=={"exit.json","exit.witness.json","request.json","stdin.bin","stdout.log","stderr.log"},
         "all six original reference process records")
    for name,row in mapped["six"].items():
        need(ident(row)==ident(old["six"][name])
             and take(row)==old["whole_six_utf8"][name].encode(),"whole original process bytes and immutable mapping")
    ra=authority(mapped)
    need(ra["timeout_seconds"]==300 and ra["memory_max_bytes"]==4294967296
         and ra["args"]==["-I","-S","-B",recorded["reference_controller"]["path"]],
         "unchanged real reference invocation")
    need(reference["schema"]=="heptatorch.cast-autograd-fixed-reference.r46.v1"
         and reference["status"]=="PASS_FIXED_TORCH_CAST_AUTOGRAD_OBSERVATIONS_ONLY"
         and reference["calls"]==3043 and reference["native_executed"]is False
         and reference["full_PyTorch_qualification"]is False and reference["upstream_original_pass_count"]is None,
         "original successful reference only, no native qualification")
    need(len(reference["eleven_checks"])==11 and all(v is True for v in reference["eleven_checks"].values()),
         "all eleven original reference environment checks")
    need(reference["torch"]==F["reference_torch"]and reference["cpu"]==F["reference_cpu"]
         and reference["environment"]==F["reference_environment"],
         "unchanged reference build CPU capability and full environment")
    for name in("controller","common","plan"):
        key="reference_controller"if name=="controller"else name
        need(reference[name]==recorded[key],"original full reference metadata: "+name)
    need(ident(reference["fixed_reference_controller"])==ident(rows["fixed_reference"])
         and ident(reference["common"])==ident(rows["common"])
         and ident(reference["plan"])==F["plan_decoded"]
         and ident(reference["observations"])==F["reference_decoded"]
         and ident(old["report"])==ident(rows["reference_report"]),"exact original reference code/plan/observations")
    return reference,mapped,{"schema":"heptatorch.current110.original3043.original-reference-mapping.v1",
        "original_report":old["report"],"physical_report":rows["reference_report"],
        "original_six":old["six"],"physical_six":mapped["six"],"whole_original_six_equal":True,
        "historical_reference_job":old["job_id"],"historical_reference_nonce":old["nonce"],
        "original_observations":reference["observations"],"all3043_original_observations":True,
        "reference_rerun":False,"Torch_executed_here":False,"historical_H_job_restarted":False}
def original_authority(original,take):
    body=definitions(original)["authority"]
    namespace={"read":take,"json":json,"pin":pin}
    exec(compile(body,"<complete original authority>","exec"),namespace)
    return namespace["authority"]
def selected_client(kind,package,index,take):
    need(kind in ("matching","canonical"),"explicit original3043 client role")
    prefix="canonical-client14"if kind=="canonical"else"client14"
    group="canonical_client14"if kind=="canonical"else"client14"
    root=clean(Path(package)/prefix);client=index[group]
    need(type(client)is dict and len(client)==14,"all fourteen selected original client files")
    for name,row in client.items():
        need(type(name)is str and name and not name.startswith("/")
             and all(p not in("",".","..")for p in name.split("/"))
             and row["path"]==str(root/name),"every selected client path exact")
        take(row)
    return root,client

def prepare_worker(q,take,authority,worker_raw):
    need(q["schema"]=="heptatorch.current110.original3043.worker-request.v1"
         and q["execution_origin"]==ORIGIN and q["resources"]==RESOURCES
         and q["client_kind"]in("matching","canonical"),"fresh independent complete native request")
    F,frozen=load_frozen(q["repo"],take);rows,values=fixed_files(q["repo"],F,take)
    need(q["frozen_inputs"]==frozen and take(q["bridge"])==Path(__file__).read_bytes(),
         "whole exact CI bridge and frozen input manifest")
    expected_worker,relation=make_worker(values["worker"],values["published_worker"],values["original_rankn_worker"])
    need(worker_raw==expected_worker and parse(take(q["worker_relation"]))==relation,
         "whole derived worker, all13 original bodies and entire inverse")
    reference,mapped,reference_mapping=historical_reference(F,rows,values,take,authority)
    need(q["reference_authority"]==mapped and q["reference"]==rows["reference_report"],
         "only explicit physical mapping of original reference records")
    for name,key in(("fixed_reference_controller","fixed_reference"),("common","common"),
                     ("strict_comparer","comparer"),("original_worker","original_rankn_worker")):
        need(q[name]==rows[key],"exact unchanged original test input: "+name)
    need(q["owner_dependencies"]=={"observer":rows["owner_observer"],"client":rows["owner_client"]},
         "two original complete Owner implementations")
    need(ident(q["plan"])==F["plan_decoded"]and ident(q["observations"])==F["reference_decoded"],
         "same complete original plan and all reference observations")
    plan=parse(take(q["plan"]));expected=parse(take(q["observations"]))
    validate_population(plan,expected,F)
    gate_row=repo_row(q["repo"],F["shared_ci_admission"])
    need(q["shared_ci_admission"]==gate_row,"exact shared complete current64 gate")
    gate=load_admission(gate_row,take)
    fact=gate.api_verify_ci_endpoint(take,q["source_lock"],q["actual_lock"])
    need(q["source_index"]==q["actual_lock"]["source_index"]==q["source_lock"]["source_index"]
         and q["cold_report"]==q["actual_lock"]["cold_report"]
         and q["native"]==q["actual_lock"]["native"],"same-run actual source native65 and machine64")
    need(parse(take(q["admission"]))==fact,"complete actual admission recomputed unchanged in worker")
    ix=parse(take(q["source_index"]));cold=parse(take(q["cold_report"]))
    client_root,client14=selected_client(q["client_kind"],q["source_lock"]["package"],ix,take)
    need(q["client_root"]==str(client_root),"exact selected original client root")
    client_fact={"status":"PASS_EXACT_CURRENT_CLIENT14_FOR_INDEPENDENT_ORIGINAL3043",
        "source_index":q["source_index"],"client_kind":q["client_kind"],
        "additional_client_overlay_applied":False,"all14_original_source_rows_read":True,
        "historical_SOURCE_and_original32_qualification_inherited":False}
    binding={"schema":"heptatorch.current110.original3043.worker-ci-binding.v1",
        "execution_origin":ORIGIN,"source_lock":q["source_lock"],"actual_lock":q["actual_lock"],
        "complete_admission":q["admission"],"original_reference":reference_mapping,
        "controller_relation":q["worker_relation"],"whole9567_original_tail":TAIL_PIN,
        "all13_original_definitions_equal":True,"resources":RESOURCES,
        "historical_H_job_completion_claimed":False,"full_SOURCE_admission":None,
        "original32_qualification":None,"numerical_qualification_inherited":False}
    return {"plan":plan,"expected":expected,"oldworker":values["original_rankn_worker"],
            "ix":ix,"cold":cold,"bound_fact":fact,"client14":client14,
            "client_overlay_fact":client_fact,"ci_execution_binding":binding}
def child_subreaper(value=None):
    need(sys.platform=="linux" and hasattr(os,"pidfd_open") and hasattr(signal,"pidfd_send_signal"),
         "Linux exact-pidfd descendant custody")
    libc=ctypes.CDLL(None,use_errno=True)
    if value is not None:
        need(libc.prctl(36,int(value),0,0,0)==0,"set child subreaper")
    actual=ctypes.c_int()
    need(libc.prctl(37,ctypes.byref(actual),0,0,0)==0,"read child subreaper")
    return actual.value
def direct_children():
    result=[];owner=os.getpid()
    for proc in Path("/proc").iterdir():
        if not proc.name.isdecimal():continue
        try:raw=(proc/"stat").read_text()
        except FileNotFoundError:continue
        fields=raw[raw.rfind(")")+2:].split()
        need(len(fields)>19,"complete process identity record")
        if int(fields[1])==owner:result.append(int(proc.name))
    return sorted(result)
def child_identity(pid):
    proc=Path("/proc")/str(pid)
    try:
        raw=(proc/"stat").read_text();fields=raw[raw.rfind(")")+2:].split()
        row={"pid":pid,"ppid":int(fields[1]),"process_group":int(fields[2]),
             "session":int(fields[3]),"start_ticks":int(fields[19]),"uid":proc.stat().st_uid,
             "cgroup_utf8":(proc/"cgroup").read_text()}
    except FileNotFoundError:return None
    need(row["ppid"]==os.getpid(),"only exact direct or adopted child may be terminated")
    return row
def kill_exact_child(pid):
    row=child_identity(pid)
    if row is None:return {"pid":pid,"already_absent":True}
    try:fd=os.pidfd_open(pid,0)
    except ProcessLookupError:return {**row,"already_exited_before_pidfd":True}
    try:
        again=child_identity(pid)
        if again is None:return {**row,"already_absent_after_pidfd":True}
        need(again["pid"]==row["pid"] and again["start_ticks"]==row["start_ticks"],
             "exact child birth identity unchanged after pidfd open")
        try:signal.pidfd_send_signal(fd,signal.SIGKILL,None,0);row["signal_sent"]="SIGKILL"
        except ProcessLookupError:row["already_exited_before_signal"]=True
    finally:os.close(fd)
    return row
def reap_adopted_children(deadline):
    records=[]
    while True:
        children=direct_children()
        if not children:return records
        need(time.monotonic()<deadline,"all original worker descendants reaped within cleanup bound")
        for pid in children:
            row=kill_exact_child(pid)
            while True:
                try:waited,status=os.waitpid(pid,os.WNOHANG)
                except ChildProcessError:
                    need(not Path("/proc").joinpath(str(pid)).exists(),"child custody was not reaped elsewhere")
                    row["already_absent_at_wait"]=True;break
                if waited:
                    row.update(wait_pid=waited,wait_status=status,
                               exit_code=os.waitstatus_to_exitcode(status),reaped=True);break
                need(time.monotonic()<deadline,"terminated adopted child reached waitpid")
                time.sleep(0.01)
            records.append(row)
def run_child(argv,env,input_raw,timeout,output,cwd):
    begin=time.monotonic();previous=child_subreaper()
    need(direct_children()==[],"worker custody begins with no pre-existing child")
    need(child_subreaper(1)==1,"worker descendants are adopted by this exact supervisor")
    proc=None;pending=None;timed_out=False;cleanup_error=None;unexpected=False
    custody={"schema":"heptatorch.current110.original3043.descendant-custody.v1",
        "owner_pid":os.getpid(),"previous_subreaper":previous,"pre_existing_children":[],
        "cleanup_timeout_seconds":15,"scope":"only own worker and its adopted descendants",
        "worker_kill":None,"adopted_children":[],"remaining_children":None,"restored_subreaper":False}
    try:
        with (output/"worker.stdout").open("xb")as stdout,(output/"worker.stderr").open("xb")as stderr:
            try:
                proc=subprocess.Popen(argv,stdin=subprocess.PIPE,stdout=stdout,stderr=stderr,
                                      cwd=str(cwd),env=env,start_new_session=True)
                custody["worker_birth"]=child_identity(proc.pid)
                try:proc.communicate(input=input_raw,timeout=timeout)
                except subprocess.TimeoutExpired:timed_out=True
                except BaseException as exc:pending=exc
            except BaseException as exc:pending=exc
            finally:
                deadline=time.monotonic()+15
                try:
                    if proc is not None:
                        if proc.poll()is None:
                            custody["worker_kill"]=kill_exact_child(proc.pid)
                            proc.wait(timeout=max(0.001,deadline-time.monotonic()))
                        if proc.stdin is not None and not proc.stdin.closed:proc.stdin.close()
                    unexpected=bool(direct_children())and not timed_out and pending is None
                    custody["adopted_children"]=reap_adopted_children(deadline)
                    custody["remaining_children"]=direct_children()
                    need(custody["remaining_children"]==[],"complete descendant quiescence before stream EOF")
                except BaseException as exc:
                    cleanup_error={"type":type(exc).__name__,"message":str(exc)}
                    custody["remaining_children"]=direct_children()
                stdout.flush();stderr.flush();os.fsync(stdout.fileno());os.fsync(stderr.fileno())
    finally:
        custody["restored_subreaper"]=child_subreaper(previous)==previous
        custody.update(timed_out=timed_out,unexpected_descendants=unexpected,cleanup_error=cleanup_error,
                       all_descendants_reaped=cleanup_error is None and custody["remaining_children"]==[])
        custody_row=put(output/"WORKER_DESCENDANT_CUSTODY.json",enc(custody))
    need(cleanup_error is None,"complete worker descendant cleanup: "+str(cleanup_error))
    if pending is not None:raise pending
    need(proc is not None and proc.returncode is not None,"original worker was actually started and reaped")
    result={"schema":"heptatorch.current110.original3043.actual-worker-process.v1",
        "argv":argv,"env":env,"cwd":str(cwd),"pid":proc.pid,"stdin":pin(input_raw),
        "timeout_seconds":timeout,"exit_code":proc.returncode,"timed_out":timed_out,
        "elapsed_seconds":time.monotonic()-begin,"stdout":observe(output/"worker.stdout")[0],
        "stderr":observe(output/"worker.stderr")[0],"stdout_EOF":True,"stderr_EOF":True,
        "child_reaped":True,"all_descendants_reaped":True,"unexpected_descendants":unexpected,
        "descendant_custody":custody_row,"execution_origin":ORIGIN,"original_H_job_completion_claimed":False}
    return result,put(output/"WORKER_PROCESS.json",enc(result))
def check_terminal(value):
    need(value["exit_code"]==0 and value["clean_eof"]is True and value["process_stopped"]is True
         and value["error"]is None and value["cleanup_errors"]==[]
         and value["stderr"]["bytes"]==value["stdout_after_responses"]["bytes"]==0,
         "complete original native/replay terminal")
def strict_diff(code):
    body=definitions(code)["diff"];namespace={}
    exec(compile(body,"<whole original strict diff>","exec"),namespace)
    return namespace["diff"]
def validate_actual(report,plan,expected,diff,q,take):
    need(report["schema"]=="heptatorch.cast-autograd-native.r46.v1"
         and report["client_kind"]==q["client_kind"]and report["client14"]==
         parse(take(q["source_index"]))["canonical_client14"if q["client_kind"]=="canonical"else"client14"],
         "complete actual original report and client role")
    for name in("source_index","cold_report","native","plan","common","strict_comparer","reference","reference_authority"):
        need(report[name]==q[name],"exact actual numerical input binding: "+name)
    need(report["scope"]==plan["scope"]and report["Python_numerical_fallback"]is False
         and report["Torch_executed"]is False and report["SOURCE_admission"]is False
         and report["full_PyTorch_qualification"]is False and report["upstream_original_pass_count"]is None,
         "original finite observation scope with no qualification substitution")
    counts=report["counts"]
    need(counts["cases"]==3043 and 0<=counts["observed"]<=3043
         and report["batch_size"]==128 and report["expected_native_sessions"]==24,
         "all original population and batch boundaries")
    actual=parse(take(report["observations"]));differences=parse(take(report["differences"]))
    evidence=parse(take(report["evidence"]));checkpoints=parse(take(report["autograd_owner_checkpoints"]))
    n=counts["observed"]
    need(len(actual)==len(evidence)==n and [r["case_id"]for r in actual]==
         [r["case_id"]for r in evidence]==list(range(n)),"complete actual ordered observation prefix")
    recomputed=[];matched=fields=values=0
    for c,want,got,ev in zip(plan["cases"],expected,actual,evidence):
        ds=diff(want,got)
        if ds:recomputed.append({"case":c,"fields":ds,"expected":want,"actual":got})
        else:matched+=1
        fields+=len(ds);values+=got["kind"]=="value"
        need(ev["matched"]==(not ds),"every actual case comparison flag")
    need(differences==recomputed and counts=={"cases":3043,"observed":n,"matched":matched,
         "mismatched":n-matched,"fields":fields,"values":values,"errors":n-values},
         "whole original strict comparator and every actual difference recomputed")
    children=report["actual_children"];batches=report["batches"]
    need(len(children)<=48 and len(batches)<=24,"complete original native child bound")
    for child in children:
        need(child=={"executable":q["native"]["path"],"argv":[q["native"]["path"]],
                     "cwd":None,"env":{"PATH":""}},"original native-only subprocess audit")
    successful=report["status"]=="PASS_NATIVE_CAST_AUTOGRAD_3043"
    if successful:
        need(n==matched==3043 and not differences and len(batches)==24 and len(children)==48,
             "full3043 pass requires all3043,all24 batches,all48 children")
        for i,batch in enumerate(batches):
            need(batch["index"]==i and batch["label"]=="case-"+str(i*128)
                 and batch["first_child"]==2*i
                 and batch["status"]=="PASS_NATIVE_OWNER_AND_WHOLE_REPLAY"
                 and batch["audit_after_release"]is True,"every original batch Owner cleanup")
            check_terminal(batch["native_terminal"]);check_terminal(batch["replay"]["terminal"])
            need(batch["replay"]["all_wire_bytes_equal"]is True
                 and batch["replay"]["owner"]["status"]=="PASS","whole original Owner replay")
    else:
        need(report["status"]in("FAIL_NATIVE_CAST_AUTOGRAD_DIFFERENCES","FAIL_NATIVE_CAST_AUTOGRAD_EXECUTION"),
             "original failure status retained")
    for row in report["watched_inputs"].values():take(row)
    return {"schema":"heptatorch.current110.original3043.entire-comparison-readback.v1",
        "population":3043,"observed":n,"matched":matched,"mismatched":n-matched,
        "batches":len(batches),"native_children":len(children),"autograd_owner_checkpoints":len(checkpoints),
        "entire_original_comparator_recomputed":True,"all_actual_differences_equal":True,
        "all_original_terminal_checks_required":True,"pass":successful}
def inventory(output):
    result={}
    for path in sorted(output.rglob("*")):
        need(not path.is_symlink(),"no symlink in original result tree")
        if path.is_dir():continue
        row,raw=observe(path);result[path.relative_to(output).as_posix()]=row
    return result
def main():
    global watch
    p=argparse.ArgumentParser()
    p.add_argument("--package",required=True);p.add_argument("--native-report",required=True)
    p.add_argument("--machine-report",required=True);p.add_argument("--head",required=True)
    p.add_argument("--output",required=True);p.add_argument("--client-kind",choices=("matching","canonical"),required=True)
    p.add_argument("--repo",default=str(Path(__file__).resolve().parents[2]))
    args=p.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize,"original isolated no-site no-bytecode execution")
    repo=clean(args.repo);output=clean(args.output);package=clean(args.package)
    need(not output.exists(),"fresh original3043 CI output directory")
    F,frozen=load_frozen(repo,read);rows,original=fixed_files(repo,F,read)
    gate_row=repo_row(repo,F["shared_ci_admission"])
    gate=load_admission(gate_row,read)
    output.mkdir(parents=True,exist_ok=False)
    started=time.monotonic();result={"schema":"heptatorch.current110.original3043.v1",
        "status":"FAIL_CI_ORIGINAL3043","execution_origin":ORIGIN,"client_kind":args.client_kind,
        "head":args.head,"resources":RESOURCES,"population":3043,"native_execution":False,
        "historical_H_job_completion_claimed":False,"full_SOURCE_admission":None,
        "original32_qualification":None,"numerical_qualification_inherited":False,"error":None}
    exit_code=1
    try:
        entry_row,entry_raw=observe(Path(__file__))
        request={"schema":"heptatorch.current110.original3043.ci-request.v1","controller":entry_row,
            "package":str(package),"actual_ci65_report":str(clean(args.native_report)),
            "actual_machine64_report":str(clean(args.machine_report)),"head":args.head,
            "client_kind":args.client_kind,"resources":RESOURCES,"frozen_inputs":frozen,
            "execution_origin":ORIGIN,"historical_H_job_completion_claimed":False}
        result["request"]=put(output/"REQUEST.json",enc(request))
        source_lock,actual_lock=gate.ci_locks(observe,package,clean(args.native_report),clean(args.machine_report),args.head)
        fact=gate.api_verify_ci_endpoint(read,source_lock,actual_lock)
        admission=put(output/"COMPLETE_CI_ADMISSION.json",enc(fact))
        source_rows=put(output/"SOURCE_LOCK.json",enc(source_lock));actual_rows=put(output/"ACTUAL_LOCK.json",enc(actual_lock))
        authority=original_authority(original["worker"],read)
        reference,mapped,reference_relation=historical_reference(F,rows,original,read,authority)
        plan_raw,expected_raw=decoded_reference(F,original)
        plan_row=put(output/"reference"/"PLAN.json",plan_raw)
        expected_row=put(output/"reference"/"OBSERVATIONS.json",expected_raw)
        result["original_reference_mapping"]=put(output/"ORIGINAL_REFERENCE_MAPPING.json",enc(reference_relation))
        plan=parse(plan_raw);del plan_raw,expected_raw
        worker,relation=make_worker(original["worker"],original["published_worker"],original["original_rankn_worker"])
        worker_row=put(output/"NATIVE_ORIGINAL3043.py",worker)
        relation_row=put(output/"WHOLE_WORKER_FORWARD_INVERSE.json",enc(relation))
        root=package/("canonical-client14"if args.client_kind=="canonical"else"client14")
        q={"schema":"heptatorch.current110.original3043.worker-request.v1","execution_origin":ORIGIN,
           "repo":str(repo),"bridge":entry_row,"worker":worker_row,"worker_relation":relation_row,
           "frozen_inputs":frozen,"shared_ci_admission":gate_row,"admission":admission,
           "source_lock":source_lock,"actual_lock":actual_lock,"resources":RESOURCES,
           "source_index":actual_lock["source_index"],"cold_report":actual_lock["cold_report"],
           "native":actual_lock["native"],"client_kind":args.client_kind,"client_root":str(root),
           "output":str(output/"actual"),"plan":plan_row,"observations":expected_row,
           "reference":rows["reference_report"],"reference_authority":mapped,
           "fixed_reference_controller":rows["fixed_reference"],"common":rows["common"],
           "strict_comparer":rows["comparer"],"original_worker":rows["original_rankn_worker"],
           "owner_dependencies":{"observer":rows["owner_observer"],"client":rows["owner_client"]},
           "purpose":"Independent CI execution of every original3043 observation, strict comparison and complete Owner/wire replay."}
        worker_request=put(output/"WORKER_REQUEST.json",enc(q))
        argv=[sys.executable,"-I","-S","-B",worker_row["path"]]
        process,process_row=run_child(argv,{"PYTHONHASHSEED":"0"},enc(q),1200,output,repo)
        result.update(worker_execution_started=True,native_execution=None,source_lock=source_rows,actual_lock=actual_rows,
            complete_ci_admission=admission,source_index=actual_lock["source_index"],
            native=actual_lock["native"],worker=worker_row,worker_request=worker_request,
            worker_relation=relation_row,worker_process=process_row)
        actual_path=output/"actual"/"REPORT.json";comparison=None
        if actual_path.is_file():
            actual_row,actual_raw=observe(actual_path);actual=parse(actual_raw)
            result["native_execution"]=len(actual["actual_children"])>0
            expected=parse(read(expected_row))
            comparison=validate_actual(actual,plan,expected,strict_diff(original["comparer"]),q,read)
            result["complete_original_report"]=actual_row
            result["complete_comparison"]=put(output/"COMPLETE_COMPARISON.json",enc(comparison))
            result["original_actual_status"]=actual["status"];result["counts"]=actual["counts"]
            del expected,actual,actual_raw
        else:
            result["complete_original_report"]=None
            result["complete_original_report_missing"]=True
        result["complete_output_inventory"]=put(output/"COMPLETE_OUTPUT_INVENTORY.json",enc(inventory(output)))
        need(process["exit_code"]==0 and not process["timed_out"]and process["stderr"]["bytes"]==0
             and process["all_descendants_reaped"]is True and process["unexpected_descendants"]is False,
             "original worker complete exit0 without timeout or stderr")
        need(comparison is not None and comparison["pass"]is True,"all original3043 comparisons passed")
        finish_watch()
        result["status"]="PASS_CI_COMPLETE_ORIGINAL3043"
        result["all_watched_inputs_unchanged"]=True;exit_code=0
    except BaseException as exc:
        result["error"]={"type":type(exc).__name__,"message":str(exc),"traceback":traceback.format_exc()}
        try:
            result["complete_output_inventory"]=put(output/"FAILURE_OUTPUT_INVENTORY.json",enc(inventory(output)))
            finish_watch();result["all_watched_inputs_unchanged"]=True
        except BaseException as secondary:
            result["final_readback_error"]={"type":type(secondary).__name__,"message":str(secondary)}
    result["elapsed_seconds"]=time.monotonic()-started
    result["watched_inputs"]=watch
    row=put(output/"REPORT.json",enc(result))
    handoff={"schema":"heptatorch.current110.original3043.handoff.v1","status":result["status"],
        "report":row,"client_kind":args.client_kind,"population":3043,"counts":result.get("counts"),
        "worker_process":result.get("worker_process"),"complete_original_report":result.get("complete_original_report"),
        "execution_origin":ORIGIN,"historical_H_job_completion_claimed":False,
        "full_SOURCE_admission":None,"original32_qualification":None,"error":result["error"]}
    hr=put(output/"HANDOFF.json",enc(handoff))
    print(json.dumps({"status":result["status"],"report":row,"handoff":hr,"error":result["error"]},sort_keys=True),flush=True)
    raise SystemExit(exit_code)
if __name__=="__main__":main()

