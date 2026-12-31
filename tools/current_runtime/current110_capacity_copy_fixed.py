import ast,copy,hashlib,json,os,stat,struct,subprocess,sys,time,traceback,types
from pathlib import Path
import zlib
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents)),str(p);ph={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in F}
 if isinstance(e,str):assert pin(b)["sha256"]==e,str(p)
 elif e:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 v=dict(**pin(b),physical=ph);assert str(p)not in watch or watch[str(p)]==v,str(p);watch[str(p)]=v;return b
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def tree(root,pins):
 root=Path(root);assert {p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(pins),str(root)
 return {n:read(root/n,e)for n,e in pins.items()}
def finish_watch():
 for p,v in list(watch.items()):read(p,v)


def need(ok, message):
 if not ok:raise ValueError(message)


def module(path, name, expected=None):
 raw=read(path,expected);value=types.ModuleType(name);value.__file__=str(path)
 exec(compile(raw,str(path),'exec'),value.__dict__);return value


def worker_argv(payload, role, output, cold, client):
 backend=role['backend'];argv=[K['python']['path'],'-I','-B']
 if backend=='native':argv.append('-S')
 argv +=[str(payload/(role['family'].upper()+'_WORKER.py')),'--backend',backend,'--output',str(output/'actual'),
  '--image',cold['native']['path'],'--client',client,'--expected',cold['native']['sha256'],
  '--repository',K['original_repository'],'--installation',str(payload/'installation.py'),
  '--wheel',K['wheel']['path'],'--pip_install',K['pip_install']['path']]
 if role['family']=='copy112':argv+=['--entry-policy',role['entry_policy']]
 return argv


def output_inventory(output):
 values={}
 for path in sorted(output.rglob('*')):
  if path.is_file():values[str(path)]=dict(**pin(read(path)),physical=watch[str(path)]['physical'])
  else:need(path.is_dir()and not path.is_symlink(),'ordinary complete probe output tree')
 return values


import argparse
import signal
import re
import resource

FROZEN_IDENTITY={'bytes': 13607, 'sha256': '22179d720e0c724d133a0a1b773bd9ca6ed9de7dd9f101701352fbc68ad2a673'}
ORIGIN = "new-independent-CI-execution"
CHILD_ENV = {'PATH':'','OMP_NUM_THREADS':'1','MKL_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1'}
RESOURCES = {"worker_timeout_seconds":330,"comparator_timeout_seconds":30,
             "native_and_replay_timeout_seconds":10,"outer_timeout_seconds":420,
             "memory_max_bytes":4294967296,"nice":19,"cpu_quota":None}

def ident(row):
    return {k:row[k] for k in ("bytes","sha256")}

def unique(items):
    result={}
    for name,value in items:
        need(name not in result,"duplicate JSON key: "+name)
        result[name]=value
    return result

def parse(raw):
    value=json.loads(raw,object_pairs_hook=unique)
    enc(value)
    return value

def clean(value):
    path=Path(value)
    need(path.is_absolute() and str(path)==os.path.abspath(path)
         and not any(p.is_symlink() for p in (path,*path.parents)),
         "ordinary absolute input or output path")
    return path

def repo_path(root,name):
    need(type(name)is str and name and not name.startswith("/")
         and all(p not in ("",".","..") for p in name.split("/")),
         "fixed repository-relative input")
    return clean(root/name)

def fixed(root,row):
    path=repo_path(root,row["path"])
    return dict(path=str(path),**ident(row)),read(path,row)

def observe(path):
    path=clean(path)
    raw=read(path)
    return dict(path=str(path),**pin(raw)),raw

def pinned(row):
    need(type(row)is dict and set(row)=={"path","bytes","sha256"},
         "exact actual evidence row")
    return read(row["path"],row)

def original_bindings(raw):
    tree_ast=ast.parse(raw)
    nodes=[node for node in tree_ast.body if isinstance(node,ast.Assign)
           and len(node.targets)==1 and isinstance(node.targets[0],ast.Name)
           and node.targets[0].id=="K"]
    need(len(nodes)==1,"one original complete binding declaration")
    call=nodes[0].value
    need(isinstance(call,ast.Call) and isinstance(call.func,ast.Attribute)
         and isinstance(call.func.value,ast.Name) and call.func.value.id=="json"
         and call.func.attr=="loads" and len(call.args)==1
         and isinstance(call.args[0],ast.Constant) and type(call.args[0].value)is str
         and call.keywords==[],"literal complete original binding metadata")
    return parse(call.args[0].value)

def load_admission(root,row):
    physical,raw=fixed(root,row)
    value=types.ModuleType("_copy_fixed_complete_ci_admission")
    value.__file__=physical["path"]
    value.__dict__.update(need=need,pin=pin,enc=enc,parse=parse,Path=Path)
    exec(compile(raw,physical["path"],"exec",dont_inherit=True,optimize=0),value.__dict__)
    need(callable(value.ci_locks) and callable(value.api_verify_ci_endpoint),
         "complete original shared CI admission functions")
    return value,physical

def bind_plan(original_raw,owner_path,family):
    original=parse(original_raw)
    count=112 if family=="copy112" else 208
    need(type(original)is dict and type(original.get("cases"))is list
         and len(original["cases"])==count and
         len({c["id"] for c in original["cases"]})==count,
         "entire original fixed ordered case population")
    old=original["owner_path"]
    before=('"owner_path": '+json.dumps(old)).encode()
    after=('"owner_path": '+json.dumps(str(owner_path))).encode()
    need(original_raw.count(before)==1 and original_raw.count(after)==0,
         "one exact original owner locator and fresh CI locator")
    result=original_raw.replace(before,after,1)
    current=parse(result)
    expected=dict(original);expected["owner_path"]=str(owner_path)
    need(current==expected and current["cases"]==original["cases"]
         and result.replace(after,before,1)==original_raw,
         "sole owner path edit, all case integers/order and complete inverse")
    if family=="copy112":
        need(current["count"]==112 and current["raw_refusals_per_current_case"]==4
             and current["raw_refusals_per_current_endpoint"]==448
             and all(len(c["rejected_versions"])==4 for c in current["cases"]),
             "all112 cases and448 exact raw refusals retained")
    inverse=dict(schema="heptatorch.current110.copy-fixed.executed-plan-relation.v1",
                 family=family,original=pin(original_raw),current=pin(result),
                 original_whole_utf8=original_raw.decode(),
                 current_whole_utf8=result.decode(),
                 edits=[dict(offset=original_raw.index(before),before_utf8=before.decode(),
                             after_utf8=after.decode())],
                 complete_forward_equal=True,complete_reverse_equal=True,
                 complete_cases_equal=True,population=count,
                 source_execution_qualification=None)
    return current,result,inverse

def history_stream(row):
    raw=bytes.fromhex(row["bytes_hex"])
    need(row["offset"]==0 and row["eof"]is True
         and row["next_offset"]==row["size"]==len(raw)
         and row["text"].encode()==raw,"complete original historical stream")
    return raw

def validate_saved_reference(root,F,family,original_plan,original_controls):
    info=F["historical"][family];count=info["count"]
    docs={};physical={};raws={}
    for name,row in info["files"].items():
        physical[name],raws[name]=fixed(root,row)
        docs[name]=parse(raws[name])
    R,A,P,I,inventory=(docs[n] for n in ("wrapper","actual","process","inputs","inventory"))
    role=K["roles"][info["role"]];base=Path(role["output"])
    need(role["backend"]=="torch" and role["family"]==family
         and info["role"]==family+"-torch","same original complete reference family")
    need(R["schema"]=="r54.copy-phase64.explicit-probe-actual.v1"
         and R["status"]=="PASS_GENUINE_REFERENCE_OBSERVATION"
         and R["role"]==info["role"] and R["backend"]=="torch"
         and R["case_count"]==count and R["reference"]is None
         and R["comparison"]is None,"genuine successful original reference wrapper")
    need(R["controls"]==dict(path=K["root"]+"/CONTROLS.json",**pin(original_controls))
         and R["original_worker_timeout_seconds"]==330
         and R["original_comparator_timeout_seconds"]==30
         and R["original_native_and_replay_timeout_seconds"]==10
         and R["new_outer_timeout_seconds"]==420
         and R["new_outer_memory_bytes"]==4294967296 and R["new_outer_nice"]==19,
         "unchanged original reference controls and resource contract")
    for field,key,name in (("actual","actual","actual/REPORT.json"),
                           ("process","process","PROCESS.json"),
                           ("inputs","inputs","ALL_INPUTS.json"),
                           ("output_inventory","inventory","COMPLETE_OUTPUT_INVENTORY.json")):
        need(R[field]==dict(path=str(base/name),**pin(raws[key])),
             "exact original reference artifact row: "+field)
    expected=worker_argv(Path(K["root"])/"payload",role,base,
                         K["endpoints"]["current"]["cold"],
                         K["endpoints"]["current"]["cold"]["candidate"]+"/client14")
    need(P["argv"]==expected and P["env"]==CHILD_ENV and P["exit_code"]==0
         and P["stdout_EOF"]is True and P["stderr_EOF"]is True
         and P["timed_out"]is False and P["stderr"]["bytes"]==0
         and P["stderr"]["sha256"]==pin(b"")["sha256"],
         "complete successful original isolated reference process")
    need(A["backend"]=="torch" and A["torch_version"]=="2.15.0+cpu"
         and A["torch_git"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and A["torch_cpu"]=="AVX512" and A["threads"]==1,
         "unchanged original Torch2.15 single-thread AVX512 reference")
    need(A["observed"]==len(A["cases"])==count
         and [r["id"] for r in A["cases"]]==[r["id"] for r in original_plan["cases"]]
         and all(r["status"]=="PASS_OBSERVATION" and r["outcome"]["kind"]=="observed"
                 for r in A["cases"]),"every original reference reaches public operation")
    installation=A["immutable_installation"]
    need(installation["status"]=="PASS_FULL_IMMUTABLE_INSTALLATION_BEFORE_AFTER"
         and installation["complete_immutable_files"]==12567
         and installation["complete_immutable_bytes"]==751277549
         and installation["actual_installed_RECORD_all_immutable_rows_verified"]is True
         and installation["all_physical_entities_before_after_equal"]is True
         and installation["mapped_Torch_entities_verified_by_complete_original_reader"]is True
         and installation["full_eleven_predicate_snapshot_pool_custody"]is False,
         "all historical immutable-installation observations retained without scope expansion")
    readback=R["installation"]["complete_original_predicates"]
    need(R["installation"]["strict_single_gzip_EOF"]is True
         and R["installation"]["explicit_field_projection"]==
             {"complete_immutable_installation":installation,
              "full_wheel_and_installation_custody":False}
         and readback["status"]=="PASS_COMPLETE_IMMUTABLE_INSTALLATION_READBACK"
         and readback["immutable_files"]==12567
         and readback["immutable_bytes"]==751277549
         and readback["before_after_equal"]is True and readback["full_gzip_EOF"]is True
         and readback["original_mapping_reader_unchanged"]is True,
         "complete original installation reader result preserved as historical evidence")
    for name,row in F["original"].items():
        legacy_name={"RUN_PROBE.original.py":"RUN_PROBE.py",
                     "CONTROLS.original.json":"CONTROLS.json"}.get(name,name)
        legacy=K["root"]+("/" if name=="CONTROLS.original.json" else "/payload/")+legacy_name
        need(legacy in I and ident(I[legacy])==ident(row),
             "exact historical original input: "+name)
    for name,row in (("python",K["python"]),("wheel",K["wheel"]),("pip_install",K["pip_install"])):
        need(row["path"] in I and ident(I[row["path"]])==ident(row),
             "exact historical reference environment input "+name)
    need(R["environment"]["complete_original_derive_executed"]is True
         and len(R["environment"]["all_eight_products_equal"])==8
         and R["environment"]["Torch_executed_by_binding"]is False,
         "complete original historical environment derivation")
    for case in A["cases"]:
        p=str(base/"actual"/case["id"]/"RESULT.json")
        need(p in inventory and ident(inventory[p])==pin(enc(case)),
             "entire original case record matches captured inventory: "+case["id"])
    for row in (R["actual"],R["process"],P["stdout"],P["stderr"]):
        need(row["path"] in inventory and ident(inventory[row["path"]])==ident(row),
             "exact original complete output inventory relation")
    launch=docs["LAUNCH.executed.json"]
    need(launch["executable"]==K["python"]["path"]
         and launch["args"]==["-I","-S","-B",K["root"]+"/payload/RUN_PROBE.py"]
         and launch["env"]=={} and launch["timeout_seconds"]==420
         and launch["memory_max_bytes"]==4294967296 and launch["nice"]==19
         and parse(launch["stdin"])==R["request"],
         "complete original historical launch and request, never replayed here")
    status,streams,review=docs["H_STATUS.original.json"],docs["H_STREAMS.original.json"],docs["ROOT_REVIEW.json"]
    start=docs["H_START.original.json"]
    need(start["audit_recorded"]is True and start["reused"]is False
         and start["launch"]["ok"]is True
         and start["job"]["launch_state"]=="launched" and start["job"]["launch_error"]is None
         and start["job"]["id"]==status["job_id"]
         and start["job"]["executable"]==launch["executable"]
         and start["job"]["args"]==launch["args"]
         and start["job"]["cwd"]==launch["cwd"] and start["job"]["env_keys"]==[]
         and start["job"]["idempotency_key"]==launch["idempotency_key"],
         "complete original launch receipt belongs to this historical successful job")
    need(status["job_id"]==streams["job_id"]==review["job_id"]
         and status["state"]=="succeeded" and status["exit_code"]==0
         and status["timed_out"]is False and status["output_complete"]is True
         and status["output_durable"]is True and status["terminal_publication_confirmed"]is True,
         "original immutable reference job really completed")
    stdout=history_stream(streams["stdout"]);stderr=history_stream(streams["stderr"])
    need(stderr==b"" and status["log_bytes"]["stdout"]["stored"]==len(stdout)
         and status["log_bytes"]["stderr"]["stored"]==0
         and status["log_truncated"]=={"stdout":False,"stderr":False},
         "whole original terminal streams without truncation")
    need(parse(stdout)==dict(actual=R["actual"],cases=count,comparison=None,
         report=dict(path=str(base/"REPORT.json"),**pin(raws["wrapper"])),
         status="PASS_GENUINE_REFERENCE_OBSERVATION"),"exact original reference success stream")
    need(review["whole_wrapper"]==pin(raws["wrapper"])
         and review["whole_actual_report"]==pin(raws["actual"])
         and review["whole_process"]==pin(raws["process"])
         and review["cases"]==count and review["complete_fixed_order"]is True,
         "whole published root reference review identifies these original bytes")
    return A,physical["actual"],dict(
        schema="heptatorch.current110.copy-fixed.pinned-historical-reference.v1",
        family=family,population=count,original_job=status["job_id"],
        artifacts=physical,all_case_records_reconstructed_equal_inventory=True,
        original_torch_version="2.15.0+cpu",original_torch_git=A["torch_git"],
        original_cpu="AVX512",original_threads=1,
        original_installation_result_preserved=True,
        historical_installation_physical_files_reread_in_CI=False,
        Torch_executed_in_CI=False,new_H_execution_record_created=False,
        numerical_qualification=None)

def check_probe_resources(raw,family,own_cgroup,own_nice):
    L=parse(raw)
    need(L["aggregate_memory_max_bytes"]==RESOURCES["memory_max_bytes"]
         and L["runtime_max_seconds"]==RESOURCES["outer_timeout_seconds"]
         and L["nice"]==RESOURCES["nice"]==own_nice and L["service_CPU_quota"]is None,
         "actual original420s/4GiB/Nice19 probe cgroup bounds")
    p=L["properties"]
    need(p["MemoryMax"]=="4294967296" and p["Nice"]=="19"
         and p["RuntimeMaxUSec"]in("7min","7min 0s","420s")
         and p["KillMode"]=="control-group" and p["CPUQuotaPerSecUSec"]=="infinity"
         and p["ControlGroup"]==L["cgroup"]
         and L["cgroup_membership"]==own_cgroup=="0::"+L["cgroup"]+"\n",
         "real current process shares original whole-group resource enforcement")
    need(L["systemctl_stderr"]=="" and
         dict(line.split("=",1) for line in L["systemctl_stdout"].splitlines())==p,
         "unmodified actual systemctl resource output")
    need(L["ancestor_CPU_limits"]
         and L["ancestor_CPU_limits"][0]["quota"]=="max"
         and all((x["quota"]=="max" or x["quota"].isdecimal())
                 and type(x["period"])is int and x["period"]>0
                 and x["cpu_max"]==x["quota"]+" "+str(x["period"])
                 for x in L["ancestor_CPU_limits"]),
         "original no-per-stage-quota predicate and entire observed ancestry")
    need(family in ("copy112","fixed208"),"declared complete family")
    return dict(record=L,current_process_cgroup=own_cgroup,observed_nice=own_nice,
                rlimit_as_used_as_memorymax=False,cpu_quota_added=False)

def run_child(argv,env,input_raw,timeout,output,stem,cwd):
    started=time.monotonic()
    proc=subprocess.Popen(argv,stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE,cwd=str(cwd),env=env,
                          start_new_session=True)
    timed_out=False
    try:
        stdout,stderr=proc.communicate(input=input_raw,timeout=timeout)
    except subprocess.TimeoutExpired:
        timed_out=True
        try:os.killpg(proc.pid,signal.SIGKILL)
        except ProcessLookupError:pass
        stdout,stderr=proc.communicate()
    except BaseException:
        try:os.killpg(proc.pid,signal.SIGKILL)
        except ProcessLookupError:pass
        proc.communicate()
        raise
    result=dict(schema="heptatorch.current110.copy-fixed.actual-child.v1",
                argv=argv,env=env,cwd=str(cwd),pid=proc.pid,
                stdin=pin(input_raw or b""),timeout_seconds=timeout,
                exit_code=proc.returncode,timed_out=timed_out,
                elapsed_seconds=time.monotonic()-started,
                stdout=put(output/(stem+".stdout.bin"),stdout),
                stderr=put(output/(stem+".stderr.bin"),stderr),
                stdout_EOF=True,stderr_EOF=True,child_reaped=True,
                execution_origin=ORIGIN,original_H_job_completion_claimed=False)
    return result,put(output/(stem+".json"),enc(result)),stdout,stderr

def validate_native_actual(actual,plan,family):
    count=112 if family=="copy112" else 208
    need(actual["backend"]=="native" and len(actual["cases"])==count
         and actual["observed"]==count
         and [r["id"] for r in actual["cases"]]==[r["id"] for r in plan["cases"]],
         "complete actual fixed population and original ordering")
    need(actual["native_imported_oracle_modules"]==[]
         and actual["immutable_installation"]is None,
         "native worker did not import or execute the oracle")
    need(actual["native_sessions"]==count,"every original native session replayed")
    for expected,result in zip(plan["cases"],actual["cases"]):
        need(result["status"]=="PASS_OBSERVATION"
             and result["ownership"]["only_descriptor_pages_remain"]is True
             and result["ownership"]["all_eight_tables_checked"]is True
             and result["replay"]["all_wire_bytes_equal"]is True,
             "complete original Owner cleanup and fresh exact wire replay: "+expected["id"])
        if family=="copy112":
            need(result["outcome"]["kind"]=="observed"
                 and result["public_copy_wire"]["actual_copy_call_verified"]is True,
                 "actual public copy operation reached and checked: "+expected["id"])
            refusals=result["raw_version_refusals"]
            need(len(refusals)==4 and
                 [r["version"] for r in refusals]==expected["rejected_versions"]
                 and all(r["status"]==7
                         and r["all_owner_bytes_and_pointer_unchanged"]is True
                         and r["owner_before"]["sha256"]==r["owner_after"]["sha256"]
                         and r["owner_before"]["length"]==r["owner_after"]["length"]
                         and r["owner_before"]["pointer"]==r["owner_after"]["pointer"]
                         for r in refusals),
                 "all four original raw refusals preserve every Owner byte and pointer")
    if family=="copy112":
        need(actual["entry_policy"]=="current" and actual["raw_refusals"]==448,
             "complete current entry version contract:112/448")
    return dict(population=count,native_sessions=count,
                all_original_Owner_cleanups=True,all_original_wire_replays=True,
                raw_refusals=448 if family=="copy112" else None,
                observation_is_not_comparison_pass=True)

def validate_comparison(comparison,plan,reference_row,actual_row,plan_row,family):
    count=112 if family=="copy112" else 208
    need(comparison["reference"]==reference_row and comparison["actual"]==actual_row
         and comparison["plan"]==plan_row and comparison["count"]==count
         and len(comparison["cases"])==count
         and [r["id"] for r in comparison["cases"]]==[r["id"] for r in plan["cases"]],
         "complete actual original comparator inputs and all ordered cases")
    need(comparison["exact_all_integer_words_including_NaN_signed_zero_and_infinity"]is True
         and comparison["exact_metadata_identity_error_type_message_warnings"]is True
         and comparison["original_cpu_profile_unchanged"]is True,
         "original exact comparison contracts retained")
    need(all(type(r["pass"])is bool and type(r["differences"])is list
             and r["pass"]==(len(r["differences"])==0) for r in comparison["cases"]),
         "every comparison pass reflects its actual complete differences")
    passed=sum(r["pass"] for r in comparison["cases"])
    need(comparison["passed"]==passed
         and comparison["status"]==("PASS" if passed==count else "FAIL"),
         "original comparison status derives from all cases")
    return passed==count

def main():
    global K
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize,"isolated assertion-enabled native CI probe")
    ap=argparse.ArgumentParser(description="Run unchanged original copy112/fixed208 against current CI65/machine64.",allow_abbrev=False)
    for name in ("repository","package","native-report","machine-report","output"):
        ap.add_argument("--"+name,type=Path,required=True)
    ap.add_argument("--family",choices=("copy112","fixed208"),required=True)
    ap.add_argument("--head",required=True)
    a=ap.parse_args()
    root,package,native_report,machine_report,O=map(clean,(a.repository,a.package,a.native_report,a.machine_report,a.output))
    need(str(root/"tools/current_runtime/current110_capacity_copy_fixed.py")==str(clean(__file__))
         and package==O.parent.parent/"capacity-prepare/result/package","explicit canonical checkout and entry")
    need(re.fullmatch("[0-9a-f]{40}",a.head)is not None,"complete actual checkout commit")
    need(native_report.parent.parent.name=="capacity-native" and
         machine_report.parent.parent.name=="capacity-machine" and
         native_report.parent.parent.parent==machine_report.parent.parent.parent==O.parent.parent
         and O.name=="result" and O.parent.name=="capacity-"+a.family,
         "one actual CI run with independent fresh family output")
    need(not O.exists() and not any(p==O or p in O.parents or O in p.parents
                                   for p in (root,native_report.parent,machine_report.parent)),
         "fresh result outside every input tree")
    frozen_path=root/"tests/current110_capacity_apps/COPY_FIXED_FROZEN_INPUTS.json"
    frozen_raw=read(frozen_path,FROZEN_IDENTITY);FROZEN=parse(frozen_raw)
    need(FROZEN["schema"]=="heptatorch.current110.copy-fixed-ci.fixed-inputs.v1"
         and FROZEN["resources"]==RESOURCES and FROZEN["numerical_qualification"]is None,
         "fixed original families, resource contract and unqualified inputs")
    original_raw={}
    for name,row in FROZEN["original"].items():
        _,original_raw[name]=fixed(root,row)
    original_dir=root/"tests/current110_copy_fixed/original"
    tree(original_dir,{name:ident(r) for name,r in FROZEN["original"].items()})
    K=original_bindings(original_raw["RUN_PROBE.original.py"])
    original_plan_raw=original_raw[a.family.upper()+"_PLAN.json"]
    original_plan=parse(original_plan_raw)
    O.mkdir(parents=True,exist_ok=False)
    started=time.monotonic();cpu=time.process_time()
    R=dict(schema="heptatorch.current110.copy-fixed-ci.actual.v1",
           status="READING_ACTUAL_CI_ENDPOINT",family=a.family,head=a.head,
           case_count=112 if a.family=="copy112" else 208,
           execution_origin=ORIGIN,historical_H_job_completion_claimed=False,
           native_execution=False,Torch_execution=False,qualification=None,
           full_SOURCE_admission=None,full_pytorch_rewrite_complete=False,
           resources=RESOURCES,error=None,processes=[])
    try:
        self_row,self_raw=observe(clean(__file__))
        put(O/"CONTROLLER.py",self_raw);put(O/"FROZEN_INPUTS.json",frozen_raw)
        invocation=dict(schema="heptatorch.current110.copy-fixed-ci.request.v1",
                        controller=self_row,argv=sys.argv,package=str(package),
                        native_report=str(native_report),machine_report=str(machine_report),
                        output=str(O),repository=str(root),family=a.family,head=a.head,
                        execution_origin=ORIGIN,historical_H_job_completion_claimed=False,
                        frozen_inputs=dict(path=str(frozen_path),**pin(frozen_raw)),
                        resource_policy=RESOURCES,numerical_qualification=None)
        R["request"]=put(O/"REQUEST.json",enc(invocation))
        limits_row,limits_raw=observe(O.parent/"OBSERVED_LIMITS.json")
        R["resource_observation"]=limits_row
        R["resource_relationship"]=check_probe_resources(limits_raw,a.family,
                  Path("/proc/self/cgroup").read_text(),os.getpriority(os.PRIO_PROCESS,0))
        need(resource.getrlimit(resource.RLIMIT_CPU)==(resource.RLIM_INFINITY,resource.RLIM_INFINITY),
             "no added per-process CPU quota")
        canonical_entry_row,_=fixed(root,FROZEN["canonical_entry"])
        R["canonical_entry"]=canonical_entry_row
        admission_module,admission_row=load_admission(root,FROZEN["common_admission"])
        source_lock,actual_lock=admission_module.ci_locks(observe,package,native_report,machine_report,a.head)
        R["source_lock"]=put(O/"SOURCE_LOCK.json",enc(source_lock))
        R["actual_lock"]=put(O/"ACTUAL_LOCK.json",enc(actual_lock))
        admission=admission_module.api_verify_ci_endpoint(pinned,source_lock,actual_lock)
        need(admission["units_decoded"]==64 and admission["processes"]==65
             and admission["all64_views_and_whole_stack_recomputed"]is True
             and admission["whole_link_request_equal"]is True,
             "complete original actual source/cold/object/stack/link admission")
        R["complete_admission"]=put(O/"COMPLETE_ADMISSION.json",enc(admission))
        R["admission_module"]=admission_row
        profile_raw=pinned(source_lock["canonical_profile"])
        need(pin(profile_raw)==ident(FROZEN["canonical_profile"]),"entire frozen canonical PROFILE")
        profile=parse(profile_raw)
        for prefix,count in (("source82",82),("client14",14),("canonical-client14",14)):
            rows={n[len(prefix)+1:]:p for n,p in profile["files"].items() if n.startswith(prefix+"/")}
            need(len(rows)==count,"complete fixed canonical source/client population")
            tree(package/prefix,rows)
        need(source_lock["base_clients"]==FROZEN["matching_client14"],
             "entire original matching client14 selected explicitly")
        reference,reference_row,reference_fact=validate_saved_reference(root,FROZEN,a.family,
                         original_plan,original_raw["CONTROLS.original.json"])
        R["historical_reference"]=put(O/"COMPLETE_HISTORICAL_REFERENCE_BINDING.json",enc(reference_fact))
        owner_path=repo_path(root,FROZEN["original"]["helpers/owner_observer.py"]["path"])
        plan,plan_raw,inverse=bind_plan(original_plan_raw,owner_path,a.family)
        plan_row=put(O/"EXECUTED_PLAN.json",plan_raw)
        need(pinned(plan_row)==plan_raw,"exact newly materialized complete plan")
        R["plan"]=plan_row;R["plan_relation"]=put(O/"COMPLETE_PLAN_WHOLE_INVERSE.json",enc(inverse))
        native=actual_lock["native"];R["native"]=native
        worker=original_dir/(a.family.upper()+"_WORKER.py")
        argv=[sys.executable,"-I","-B","-S",str(worker),
              "--backend","native","--output",str(O/"actual"),
              "--image",native["path"],"--client",str(package/"client14"),
              "--expected",native["sha256"],"--repository",str(root),
              "--installation",str(original_dir/"installation.py"),
              "--wheel",K["wheel"]["path"],"--pip_install",K["pip_install"]["path"]]
        if a.family=="copy112":argv+=["--entry-policy","current"]
        R["native_execution_requested"]=True
        R["native_execution"]=None
        worker_process,worker_row,worker_out,worker_err=run_child(argv,CHILD_ENV,plan_raw,330,O,"WORKER",root)
        R["processes"].append(worker_row);R["worker"]=worker_row
        R["historical_oracle_arguments_unused_by_native_worker"]={
            "wheel":K["wheel"]["path"],"pip_install":K["pip_install"]["path"],
            "Torch_execution":False,"current_existence_claimed":False}
        actual_path=O/"actual/REPORT.json"
        if actual_path.is_file():
            actual_row,actual_raw=observe(actual_path);R["actual"]=actual_row
            actual=parse(actual_raw)
            R["native_execution"]=True if actual.get("native_sessions",0)>0 else None
        else:
            raise AssertionError("original worker did not produce its complete report")
        need(worker_process["exit_code"]==0 and worker_process["timed_out"]is False
             and worker_err==b"","complete original worker success with original330-second bound")
        R["actual_observation"]=validate_native_actual(actual,plan,a.family)
        compare=original_dir/(a.family.upper()+"_COMPARE.py")
        ca=[sys.executable,"-I","-B","-S",str(compare),
            "--reference",reference_row["path"],"--actual",str(actual_path),
            "--plan",plan_row["path"],"--output",str(O/"COMPARISON.json")]
        cp,cp_row,co,ce=run_child(ca,{"PATH":""},b"",30,O,"COMPARISON_PROCESS",root)
        R["processes"].append(cp_row)
        need(cp["exit_code"]in(0,1) and cp["timed_out"]is False and ce==b"",
             "complete original comparator terminal with original30-second bound")
        comparison_row,comparison_raw=observe(O/"COMPARISON.json")
        comparison=parse(comparison_raw)
        passed=validate_comparison(comparison,plan,reference_row,actual_row,plan_row,a.family)
        need(cp["exit_code"]==(0 if passed else 1),"original comparator exit agrees with all cases")
        R["comparison"]=comparison_row
        R["comparison_passed"]=comparison["passed"]
        R["status"]="PASS_COMPLETE_ORIGINAL_NATIVE_COMPARISON" if passed else "FAIL_COMPLETE_ORIGINAL_NATIVE_COMPARISON"
        tree(original_dir,{name:ident(r) for name,r in FROZEN["original"].items()})
        for prefix in ("source82","client14","canonical-client14"):
            tree(package/prefix,{n[len(prefix)+1:]:p for n,p in profile["files"].items() if n.startswith(prefix+"/")})
        finish_watch()
        R["all_inputs_unchanged"]=True
    except BaseException as error:
        R.update(status="FAIL_COMPLETE_ORIGINAL_NATIVE_PROBE",
                 error=dict(type=type(error).__name__,message=str(error)),
                 traceback=traceback.format_exc())
        put(O/"FAILURE.json",enc(R))
    try:
        R["output_inventory"]=put(O/"COMPLETE_OUTPUT_INVENTORY.json",enc(output_inventory(O)))
        finish_watch();R["all_inputs_unchanged"]=True
    except BaseException as error:
        R.update(status="FAIL_COMPLETE_ORIGINAL_NATIVE_PROBE",
                 final_readback_error=dict(type=type(error).__name__,message=str(error)),
                 final_readback_traceback=traceback.format_exc(),all_inputs_unchanged=False)
    R.update(elapsed_seconds=time.monotonic()-started,controller_cpu_seconds=time.process_time()-cpu,
             controller_maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
             complete_inputs=put(O/"COMPLETE_INPUT_READBACK.json",enc(watch)))
    report=put(O/"REPORT.json",enc(R))
    handoff=put(O/"HANDOFF.json",enc(dict(status=R["status"],report=report,
        comparison=R.get("comparison"),actual=R.get("actual"),
        case_count=R["case_count"],execution_origin=ORIGIN,
        historical_H_job_completion_claimed=False,full_runtime_qualification=None)))
    print(json.dumps(dict(status=R["status"],report=report,handoff=handoff,
          case_count=R["case_count"],comparison_passed=R.get("comparison_passed"),
          error=R["error"]),sort_keys=True),flush=True)
    return 0 if R["status"]=="PASS_COMPLETE_ORIGINAL_NATIVE_COMPARISON" else 1

if __name__=="__main__":
    raise SystemExit(main())
