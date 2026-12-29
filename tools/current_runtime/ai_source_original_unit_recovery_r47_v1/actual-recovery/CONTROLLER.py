"""Recover only one completed failed SOURCE user unit and archive its unstarted output.
No SOURCE, model, compiler or native image is started; no target-unit process is stopped or killed.
"""
import ctypes,errno,hashlib,json,os,resource,signal,stat,subprocess,sys,time,traceback
from pathlib import Path
H=Path("/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1")
UNIT="heptatorch-r47-c188-page-cursor-current47-source-v1-followupv2.service"
ROOT=H/"ai-source-actual-v2"
ARCHIVE=H/"ai-source-actual-v2-unit-already-exists-failure-v1"
PROPOSAL=H/"ai-source-proposal-v2"
STAGE=H/"ai-source-controls-v2"
OUT=H/"ai-source-terminal-unit-recovery-v1"
FIELDS=("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns","st_mode","st_uid","st_gid","st_nlink")
STATE=("Id","LoadState","ActiveState","SubState","Result","MainPID","ControlPID","ExecMainPID","ControlGroup","Job","InvocationID","ExecMainExitTimestampMonotonic","InactiveEnterTimestampMonotonic")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def ident(row):return {k:row[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pairs(rows):
 value={}
 for k,v in rows:need(k not in value,"unique JSON key");value[k]=v
 return value
def parse(raw):return json.loads(raw,object_pairs_hook=pairs)
def ordinary(p):
 p=Path(p);need(p.is_absolute()and str(p)==os.fspath(p)and ".."not in p.parts,"absolute normalized path")
 need(not any(x.is_symlink()for x in(p,*p.parents)),"ordinary path without symlinks")
 return p
def read(p,expected=None):
 p=ordinary(p);fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link file")
  with os.fdopen(fd,"rb",closefd=False)as f:raw=f.read()
  b=os.fstat(fd);c=p.lstat()
  need(all(getattr(a,k)==getattr(b,k)==getattr(c,k)for k in FIELDS),"entire stable file entity")
 finally:os.close(fd)
 if expected is not None:need(pin(raw)==ident(expected),"whole expected file bytes "+str(p))
 return raw,{k:getattr(a,k)for k in FIELDS}
def put(p,value):
 p=ordinary(p);raw=value if type(value)is bytes else enc(value);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 need(read(p)[0]==raw,"whole create-only output")
 dfd=os.open(p.parent,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
 try:os.fsync(dfd)
 finally:os.close(dfd)
 return dict(path=str(p),**pin(raw))
def tree(root):
 root=ordinary(root);need(root.is_dir(),"actual failed-output directory")
 files=[];dirs=[]
 for p in root.rglob("*"):
  need(not p.is_symlink(),"ordinary archived tree member")
  mode=p.lstat().st_mode
  need(stat.S_ISREG(mode)or stat.S_ISDIR(mode),"only original regular files/directories")
  (files if stat.S_ISREG(mode)else dirs).append(p.relative_to(root).as_posix())
 return sorted(files),sorted(dirs)
def stage_readback(q):
 files,dirs=tree(STAGE);need(files==sorted(q["stage_files"])and not dirs,"all15 exact original stage files")
 rows=[]
 for n,e in q["stage_files"].items():
  raw,entity=read(STAGE/n,e);rows.append(dict(path=str(STAGE/n),**pin(raw),entity=entity))
 need(len(rows)==15,"whole original15 stage population")
 return rows
def command(args,env,label):
 start=time.monotonic_ns()
 try:
  p=subprocess.run(args,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env,timeout=3)
  row=dict(argv=args,exit_code=p.returncode,stdout=put(OUT/(label+".stdout"),p.stdout),
   stderr=put(OUT/(label+".stderr"),p.stderr),elapsed_ns=time.monotonic_ns()-start)
 except subprocess.TimeoutExpired as error:
  row=dict(argv=args,timeout=True,stdout=put(OUT/(label+".stdout"),error.stdout or b""),
   stderr=put(OUT/(label+".stderr"),error.stderr or b""),elapsed_ns=time.monotonic_ns()-start)
  put(OUT/(label+".json"),row);raise
 put(OUT/(label+".json"),row)
 return row,p.stdout,p.stderr
def show(env,label):
 args=["/usr/bin/systemctl","--user","show","--all","--no-pager",UNIT]
 record,stdout,stderr=command(args,env,label);values={}
 need(record["exit_code"]in(0,1,4),"complete actual user-unit query")
 for line in stdout.decode("utf-8").splitlines():
  k,sep,v=line.partition("=");need(sep and k and k not in values,"unique complete systemd property")
  values[k]=v
 need(values.get("Id")==UNIT,"only the explicitly named SOURCE user unit")
 return record,values
def no_live_pid(pid):
 need(pid.isdecimal(),"decimal actual process id")
 number=int(pid)
 need(number==0 or not Path("/proc/"+str(number)).exists(),"no live or reused recorded process identifier")
 return dict(pid=number,proc_entry_absent=number==0 or not Path("/proc/"+str(number)).exists())
def no_live_unit(values,require_failed=True):
 need(values.get("Id")==UNIT and values.get("Job","")in("","0"),"fixed unit without pending job")
 need(values.get("ActiveState")in("failed","inactive")and values.get("SubState")in("failed","dead"),"only an inactive or failed terminal unit")
 need(values.get("MainPID")=="0"and values.get("ControlPID")=="0","no live main or control process")
 if require_failed:need(values.get("LoadState")=="loaded"and values.get("Transient")=="yes","original completed transient user unit")
 checks=[no_live_pid(values[k])for k in("MainPID","ControlPID","ExecMainPID")]
 cg=values.get("ControlGroup");need(type(cg)is str,"complete original cgroup property")
 rows=[]
 if cg:
  rel=Path(cg);need(rel.is_absolute()and ".."not in rel.parts and rel.name==UNIT,"one exact named SOURCE cgroup")
  path=ordinary(Path("/sys/fs/cgroup")/cg.lstrip("/"))
  if path.exists():
   need(path.is_dir(),"actual terminal cgroup directory")
   for directory in [path,*[p for p in path.rglob("*")if p.is_dir()]]:
    need(not directory.is_symlink(),"ordinary actual cgroup directory")
    p=directory/"cgroup.procs"
    with p.open("rb")as f:raw=f.read()
    need(not raw.strip(),"no process in terminal unit or descendant cgroup")
    rows.append(dict(path=str(p),raw_utf8=raw.decode()))
 return dict(process_identifiers=checks,cgroup=cg,empty_cgroup_process_files=rows)

def unwrap(raw):
 value=parse(raw);blocks=value["content"]
 need(value.get("isError")is False and len(blocks)==1 and blocks[0]["type"]=="text","complete original successful MCP response")
 return parse(blocks[0]["text"])
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated recovery controller")
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)
 code=sys.orig_argv[-1].encode();qraw=sys.stdin.buffer.read();q=parse(qraw)
 need(q["schema"]=="r47.ai-source.one-terminal-unit-explicit-recovery-request.v1"and pin(code)==q["controller"]
  and q["allow_one_reset_failed"]is True and q["allow_process_kill"]is False and q["allow_SOURCE_execution"]is False,
  "only one fixed terminal-unit metadata recovery is authorized")
 need(q["unit"]==UNIT and q["original_output"]==str(ROOT)and q["archive_output"]==str(ARCHIVE)
  and q["source_output"]==str(PROPOSAL)and q["output"]==str(OUT),"all exact independent recovery paths")
 need(os.getuid()==1000 and os.geteuid()==1000,"same original unprivileged operator account")
 need(not ordinary(OUT).exists()and not ordinary(ARCHIVE).exists()and not ordinary(PROPOSAL).exists(),
  "fresh evidence/archive and SOURCE has never entered")
 libc=ctypes.CDLL(None,use_errno=True);rename=libc.renameat2
 rename.argtypes=(ctypes.c_int,ctypes.c_char_p,ctypes.c_int,ctypes.c_char_p,ctypes.c_uint);rename.restype=ctypes.c_int
 original_bundle=q["original_failure"]["whole_utf8"].encode()
 need(pin(original_bundle)==ident(q["original_failure"])==dict(bytes=11654,sha256="ec7ecc8a63548fece67e582e3f8a5e45ca679e8145dbc592f72a2df577237603"),
  "entire original3 MCP and four failure records fixed")
 bundle=parse(original_bundle)
 need(bundle["schema"]=="r47.ai-source.stage15.pre-entry-unit-failure-complete-receipts.v2"
  and bundle["job_id"]=="1a2c1d0cc14-49c7-15e5f"and bundle["source_body_entered"]is False
  and bundle["original_supervisor_failure"]=="unit must not already exist"and bundle["full_SOURCE_admission"]is None,
  "this exact pre-entry failed outer execution")
 status=unwrap(bundle["original_MCP"]["STATUS"]);streams=unwrap(bundle["original_MCP"]["STREAMS"])
 need(status["job_id"]==bundle["job_id"]and status["state"]=="failed"and status["exit_code"]==1
  and status["timed_out"]is False and status["output_complete"]is True and status["output_durable"]is True,
  "original outer process terminal complete before recovery")
 need(streams["job_id"]==bundle["job_id"]and streams["stdout"]["eof"]is True and streams["stderr"]["eof"]is True
  and streams["stdout"]["offset"]==0 and streams["stdout"]["next_offset"]==streams["stdout"]["size"]==315
  and streams["stderr"]["size"]==0,"entire original terminal streams")
 expected={"FINAL_REPORT.json","HANDOFF.json","ALL_ARTIFACTS.json","receipts/page-cursor-current47-source-v1/UNIT_BEFORE.json"}
 files,dirs=tree(ROOT)
 need(set(files)==expected and dirs==["receipts","receipts/page-cursor-current47-source-v1"],"all four exact failure files and no inner SOURCE receipts")
 pinned={("receipts/page-cursor-current47-source-v1/UNIT_BEFORE.json"if e["name"]=="UNIT_BEFORE.json"else e["name"]):e for e in bundle["files"]}
 need(set(pinned)==expected,"full original failure-row closure")
 originals={};original_entities={};failure_rows=[]
 for name in files:
  raw,entity=read(ROOT/name,pinned[name])
  need(raw==pinned[name]["utf8"].encode(),"whole original failed output bytes")
  originals[name]=raw;original_entities[name]=entity
  failure_rows.append(dict(path=str(ROOT/name),relative=name,**pin(raw),entity=entity,whole_utf8=raw.decode("utf-8")))
 result=parse(originals["FINAL_REPORT.json"]);handoff=parse(originals["HANDOFF.json"])
 need(result["status"]=="FAIL_ACTUAL_CURRENT47_PAGE_CURSOR_COMPLETE_SOURCE_AND_ORIGINAL_POPULATIONS"
  and result["error"]["type"]=="ValueError"and result["error"]["message"]=="unit must not already exist"
  and all(result[n]is False for n in("HIA_interpreter_executed","model_replayed","native_executed","compiler_executed"))
  and handoff["actual_receipt"]is None and handoff["actual_source"]is None,"no SOURCE/model process entered in this failed attempt")
 stage_before=stage_readback(q);root_stat=ROOT.stat()
 OUT.mkdir(parents=True)
 wall=time.monotonic_ns();R=dict(schema="r47.ai-source.one-terminal-unit-recovery-result.v1",status="STARTING",
  unit=UNIT,source_started=False,model_started=False,native_started=False,compiler_started=False,
  target_unit_process_killed=False,target_unit_process_stopped=False,source_code_changed=False,source_budget_changed=False,
  root_failure_job=bundle["job_id"],reset_failed_attempted=False,reset_failed_performed=False,archive_renamed=False,full_SOURCE_admission=None)
 try:
  put(OUT/"CONTROLLER.py",code);put(OUT/"REQUEST.json",qraw)
  put(OUT/"ORIGINAL_FAILURE_COMPLETE_BUNDLE.json",original_bundle)
  original_capture=put(OUT/"COMPLETE_FOUR_FAILURE_FILE_ENTITIES.json",dict(files=failure_rows,original_directories=dirs,
   root_entity={k:getattr(root_stat,k)for k in FIELDS},stage_files=stage_before))
  env=dict(PATH="/usr/bin:/bin",LC_ALL="C.UTF-8",XDG_RUNTIME_DIR="/run/user/"+str(os.getuid()),
   DBUS_SESSION_BUS_ADDRESS="unix:path=/run/user/"+str(os.getuid())+"/bus")
  bus=ordinary(Path(env["XDG_RUNTIME_DIR"])/"bus");need(stat.S_ISSOCK(bus.stat().st_mode)and bus.stat().st_uid==os.getuid(),"same existing authorized user bus")
  first,values=show(env,"UNIT_FULL_BEFORE")
  previous_unit=parse(originals["receipts/page-cursor-current47-source-v1/UNIT_BEFORE.json"]);previous_fields={}
  for line in previous_unit["stdout"].splitlines():
   key,sep,value=line.partition("=");need(sep and key not in previous_fields,"complete original unit-before fields");previous_fields[key]=value
  need(previous_unit["exit_code"]==0 and previous_unit["stderr"]=="" and set(previous_fields)=={"Id","LoadState","ActiveState","SubState","Result","ExecMainCode","ExecMainStatus","MainPID","ControlGroup","MemoryMax","RuntimeMaxUSec"}
   and all(values.get(k)==v for k,v in previous_fields.items()),"same complete failed unit identity and original180s/2GiB before recovery")
  first_empty=no_live_unit(values)
  rejected=[]
  for name,key,bad,expected_error in (
   ("wrong_unit","Id",UNIT+"-other","fixed unit"),("active","ActiveState","active","terminal unit"),
   ("running","SubState","running","terminal unit"),("main_pid","MainPID","1","main or control"),
   ("control_pid","ControlPID","1","main or control"),("pending_job","Job","1","pending job"),
   ("not_loaded","LoadState","not-found","transient user unit"),("not_transient","Transient","no","transient user unit")):
   wrong=dict(values);wrong[key]=bad
   try:no_live_unit(wrong)
   except AssertionError as error:
    need(expected_error in str(error),"exact rejected unsafe recovery condition")
    rejected.append(dict(name=name,error=str(error)))
   else:raise AssertionError("unsafe recovery condition accepted "+name)
  need(len(rejected)==8,"all eight unsafe-state controls")
  put(OUT/"RECOVERY_STATE_CONTROLS.json",rejected)
  second,current=show(env,"UNIT_FULL_IMMEDIATELY_BEFORE_RESET")
  second_empty=no_live_unit(current)
  need({k:values[k]for k in STATE}=={k:current[k]for k in STATE},"same terminal invocation before reset")
  put(OUT/"COMPLETE_TERMINAL_UNIT_PRECONDITIONS.json",dict(first=first,second=second,first_no_processes=first_empty,
   second_no_processes=second_empty,complete_original_failure=original_capture,guard_fields={k:current[k]for k in STATE}))
  need(not PROPOSAL.exists()and not ARCHIVE.exists()and tree(ROOT)==(files,dirs),"same unstarted output closure immediately before reset")
  for name in files:need(read(ROOT/name,pinned[name])==(originals[name],original_entities[name]),"all original entities stable before reset")
  R["reset_failed_attempted"]=True
  reset,stdout,stderr=command(["/usr/bin/systemctl","--user","reset-failed",UNIT],env,"RESET_ONE_TERMINAL_UNIT")
  R["reset_record"]=reset
  need(reset["exit_code"]==0 and not stderr,"exact one successful reset-failed; no stop or kill")
  R["reset_failed_performed"]=True
  after_rows=[];recovered=False
  for index in range(5):
   after,state=show(env,"UNIT_FULL_AFTER_RESET_"+str(index));after_rows.append(after)
   no_live_unit(state,require_failed=False)
   if state.get("LoadState")=="not-found"and state.get("ActiveState")=="inactive"and state.get("SubState")=="dead":
    recovered=True;break
   time.sleep(0.1)
  need(recovered,"unchanged original supervisor now sees LoadState=not-found")
  need(not PROPOSAL.exists()and not ARCHIVE.exists()and tree(ROOT)==(files,dirs),"exact archive preconditions")
  for name in files:need(read(ROOT/name,pinned[name])==(originals[name],original_entities[name]),"all four failure entities retained before rename")
  need(stage_readback(q)==stage_before,"all15 original stage bytes and entities unchanged")
  dfd=os.open(H,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
  try:
   need(rename(dfd,os.fsencode(ROOT.name),dfd,os.fsencode(ARCHIVE.name),1)==0,
    "atomic same-parent RENAME_NOREPLACE archive: "+os.strerror(ctypes.get_errno()))
   os.fsync(dfd)
  finally:os.close(dfd)
  R["archive_renamed"]=True
  need(not ROOT.exists()and ARCHIVE.is_dir()and not PROPOSAL.exists()and tree(ARCHIVE)==(files,dirs),"exact archived tree and fresh original output paths")
  need((ARCHIVE.stat().st_dev,ARCHIVE.stat().st_ino)==(root_stat.st_dev,root_stat.st_ino),"original complete directory inode preserved")
  mappings=[]
  for name in files:
   raw,entity=read(ARCHIVE/name,pinned[name])
   need(raw==originals[name]and entity==original_entities[name],"every original file inode/stat9 and whole byte unchanged")
   mappings.append(dict(original_path=str(ROOT/name),archive_path=str(ARCHIVE/name),**pin(raw),original_entity=original_entities[name],actual_archive_entity=entity))
  final_unit,final_state=show(env,"UNIT_FULL_FINAL")
  no_live_unit(final_state,require_failed=False)
  need(final_state["LoadState"]=="not-found"and final_state["ActiveState"]=="inactive"and final_state["SubState"]=="dead","original supervisor load precondition remains true")
  need(stage_readback(q)==stage_before,"entire original stage remains unchanged after recovery")
  archive_proof=put(OUT/"COMPLETE_NO_REPLACE_FAILURE_ARCHIVE.json",dict(files=mappings,original_directories=dirs,
   original_root=str(ROOT),actual_archive_root=str(ARCHIVE),same_original_directory_inode=True,
   all_four_original_file_stat9_and_bytes_unchanged=True,all15_stage_files_unchanged=True,
   original_supervisor_unit_absence_precondition_met=True,source_output_never_created=True))
  R.update(status="PASS_ONE_TERMINAL_UNIT_RECOVERED_AND_COMPLETE_UNSTARTED_OUTPUT_ARCHIVED_ONLY",archive=archive_proof,
   unit_after_reset=after_rows,unit_final=final_unit,unsafe_state_negative_controls=8,
   original_SOURCE_stage_and_output_locators_preserved=True,next_SOURCE_launch_requires_new_H_idempotency_key=True)
 except BaseException as error:
  R.update(status="FAIL_TERMINAL_UNIT_RECOVERY",error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
 finally:
  R.update(elapsed_ns=time.monotonic_ns()-wall,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
   resource=dict(cpu_seconds=10,alarm_seconds=30,memory_max_bytes=268435456))
  row=put(OUT/"REPORT.json",R);print(json.dumps(dict(status=R["status"],report=row),sort_keys=True),flush=True)
 return 0 if R["status"]=="PASS_ONE_TERMINAL_UNIT_RECOVERED_AND_COMPLETE_UNSTARTED_OUTPUT_ARCHIVED_ONLY"else 1
if __name__=="__main__":raise SystemExit(main())
