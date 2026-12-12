#!/usr/bin/env python3
"""Explicit retired-unknown recovery source check; never starts compiler or image."""
from pathlib import Path
import ast,hashlib,json,os,stat,sys,time,traceback
CONFIG=json.loads(r'''{"original_controller":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/run-rankn152-singleton-copy1433-own-cold-v1.py","bytes":15694,"sha256":"b4fa4a3e8b4f21571d1e3ad4db556656b5932638fbdf1d4f8c474be8d65a3b83"},"controller":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/run-rankn152-singleton-copy1433-own-cold-recovery-v2.py","bytes":15721,"sha256":"0ebcaf1a704df8ce31ca3b5e0874ea898c4d6ed344afaa92bdafe8d8d73b64c2"},"derivation":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/run-rankn152-singleton-copy1433-own-cold-recovery-v2-derivation.json","bytes":36042,"sha256":"e8b3924dcb978463cdbe83a18adf0dcb69ea5ab1ed95b33c749bf0093f2e8d2d"},"intent":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1433-own-cold-recovery-intent-v2.json","bytes":8177,"sha256":"f827a749fc87cd4a728d4d827ce25556be4f90f62669e492e4cd258c767cf287"},"original_intent":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1433-own-cold-intent-v1.json","bytes":6939,"sha256":"a29898ef1868f124af786d27fcecb8805665847406f56a816c2d8a7d414eb398"},"unknown_authority":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1433-own-cold-v1-launch-unknown-retirement-authority.json","bytes":5008,"sha256":"7078addce6332173e980e9df4ae46d4f2ac0e5d7ea151d85dec6a0f4510fd5f2"},"root_review":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/root-reviewed-singleton1433-own-cold-v1.json","bytes":3507,"sha256":"4af9119660fc5e239101c4b256c2f42a205df2aa079636f79ce2c0078686f53e"},"output":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton-copy1433-draft-v1/cold-controller-recovery-source-v2"}''')
O=Path(CONFIG["output"]);WATCH={}
def need(v,m):
 if not v:raise AssertionError(m)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path,pin=None):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink(),"single-link regular source")
 raw=p.read_bytes();b=p.lstat()
 need((a.st_dev,a.st_ino,a.st_size,a.st_mode,a.st_mtime_ns,a.st_ctime_ns)==(b.st_dev,b.st_ino,b.st_size,b.st_mode,b.st_mtime_ns,b.st_ctime_ns)and len(raw)==a.st_size and(pin is None or sha(raw)==pin),"whole stable source "+str(p))
 row=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(a.st_mode));need(str(p)not in WATCH or WATCH[str(p)]==row,"one full source identity");WATCH[str(p)]=row;return raw
def pinned(row):
 raw=read(row["path"],row["sha256"]);need(len(raw)==row["bytes"],"complete pinned byte length");return raw
def dump(name,value):
 with(O/name).open("xb")as f:f.write((json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
def raw_tool(result):
 need(result["isError"]is False,"actual successful tool return")
 blocks=[x["text"]for x in result["content"]if x["type"]=="text"];need(len(blocks)==1,"one complete original JSON");return json.loads(blocks[0])
def deny(event,args):
 if event in("subprocess.Popen","os.system","os.fork","os.posix_spawn"):raise RuntimeError("recovery source check cannot execute a child")
 if event=="import"and args and(args[0]=="torch"or args[0].startswith("torch.")):raise RuntimeError("no Torch")
def observe_current_identity(original):
 uid=os.getuid();myself=os.getpid();job="1a26a223f1e-10ced-ea55"
 exact={original["controller"]["path"],original["request"]["idempotency_key"]}
 outputs=[original["plan"][k]for k in("output","partition","build")]
 boot=Path("/proc/sys/kernel/random/boot_id").read_text().strip();seen=0;exited=[];denied=[];matches=[]
 for p in sorted(Path("/proc").iterdir(),key=lambda x:int(x.name)if x.name.isdigit()else -1):
  if not p.name.isdigit()or int(p.name)==myself:continue
  try:
   if p.stat().st_uid!=uid:continue
   cmd=(p/"cmdline").read_bytes();cg=(p/"cgroup").read_text();ps=(p/"stat").read_text();seen+=1
   args=[x.decode("utf8","surrogateescape")for x in cmd.split(b"\0")if x]
   match=any(a in exact or any(a==base or a.startswith(base+"/")for base in outputs)or job in a for a in args)or job in cg
   if match:
    fields=ps.rsplit(")",1)[1].split()
    matches.append(dict(pid=int(p.name),start_ticks=int(fields[19]),argv=args,cgroup=cg))
  except(FileNotFoundError,ProcessLookupError):exited.append(int(p.name))
  except PermissionError:denied.append(int(p.name))
 need(not denied,"no unreadable current same-uid processes")
 need(not matches,"original identity has a current process match")
 return dict(uid=uid,boot_id=boot,observed_unix_ns=time.time_ns(),current_same_uid_processes_read=seen,exited_during_read=exited,unreadable=denied,matching_current_processes=matches,historical_execution_outcome="unknown",scope="current same-uid exact original controller/key/job/cgroup/output arguments only")
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"fixed isolated pure interpreter")
 need(not O.exists(),"fresh independent recovery source output");O.mkdir();start=time.monotonic();sys.addaudithook(deny)
 try:
  old=pinned(CONFIG["original_controller"]);new=pinned(CONFIG["controller"]);d=json.loads(pinned(CONFIG["derivation"]));oldintent=json.loads(pinned(CONFIG["original_intent"]));intent=json.loads(pinned(CONFIG["intent"]));pinned(CONFIG["root_review"])
  need(d["before"].encode()==old and d["after"].encode()==new and len(d["edits"])==1,"complete controller before/after and one exact output edit")
  restored=new;forward=old
  for e in d["edits"]:
   need(forward.count(e["before"].encode())==1 and restored.count(e["after"].encode())==1,"unique complete boundary")
   forward=forward.replace(e["before"].encode(),e["after"].encode());restored=restored.replace(e["after"].encode(),e["before"].encode())
  need(forward==new and restored==old,"whole module forward and inverse")
  prior={n.name:ast.get_source_segment(old.decode(),n)for n in ast.parse(old).body if isinstance(n,ast.FunctionDef)}
  current={n.name:ast.get_source_segment(new.decode(),n)for n in ast.parse(new).body if isinstance(n,ast.FunctionDef)}
  need(prior==current,"every complete function body byte-identical")
  changed=[k for k in oldintent["request"]if oldintent["request"][k]!=intent["request"].get(k)]
  need(set(oldintent["request"])==set(intent["request"])and changed==["args","idempotency_key"],"only explicit request identity and controller binding differ")
  need(intent["request"]==d["recovery_request"]and oldintent["request"]==d["original_request"],"whole exact request pair")
  need(oldintent["candidate"]==intent["candidate"]and oldintent["actual_source"]==intent["actual_source"]and oldintent["boundaries"]==intent["boundaries"],"all actual source identities and boundaries unchanged")
  for k,v in oldintent["plan"].items():
   if k not in("output","partition","build"):need(intent["plan"][k]==v,"every original limit and source plan "+k)
  unknown=json.loads(pinned(CONFIG["unknown_authority"]));launch=raw_tool(unknown["launch"]);retire=raw_tool(unknown["retirement"])
  need(unknown["original_request"]==oldintent["request"]and launch["job"]["id"]=="1a26a223f1e-10ced-ea55"and launch["job"]["launch_state"]=="launch_unknown","actual unchanged original unknown request")
  need(retire["job_id"]==launch["job"]["id"]and retire["request_digest"]==launch["job"]["request_digest"]=="5f7fe514e63783ed52d163d302618909078675831f7c73b79b8f17621318f124"and retire["state"]=="retired_unobserved"and retire["future_original_launch_fenced"]is True and retire["retirement_publication_confirmed"]is True and retire["historical_execution_outcome"]=="unknown"and retire["original_request_must_not_be_replayed"]is True,"exact confirmed fence without invented historical outcome")
  observations=[observe_current_identity(oldintent)];time.sleep(1);observations.append(observe_current_identity(oldintent));need(observations[0]["boot_id"]==observations[1]["boot_id"],"same observed boot")
  for key in("output","partition","build"):
   need(not Path(oldintent["plan"][key]).exists()and not Path(intent["plan"][key]).exists(),"original and new named workload outputs absent")
  module=type(sys)("singleton1433_explicit_recovery_preflight");module.__file__=CONFIG["controller"]["path"];sys.modules[module.__name__]=module
  exec(compile(new,module.__file__,"exec",dont_inherit=True,optimize=0),module.__dict__)
  source,proof,contract=module.source_admission()
  builder=module.load(module.T/"tensor_rankn_unified1396_v2/build_portable.py","6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead","singleton1433_recovery_fixed_build")
  manifest=json.loads(module.read(module.S/"partition/manifest.json",module.MANIFEST_SHA))
  runtime,units,summary=builder.check_sources(manifest,module.S/"partition",module.read)
  need(sha(runtime)==module.SOURCE and summary["functions"]==summary["complete_core_bodies_matched"]==1433 and len(units)==27 and builder.LIMITS==contract["unit_limits"]==source["fixed_limits"],"entire actual source/27units/all original limits")
  for path,row in list(module.WATCH.items()):module.read(path,row["sha256"])
  for path,row in list(WATCH.items()):read(path,row["sha256"])
  need(not module.O.exists()and not module.PD.exists()and not module.D.exists(),"no cold artifacts created")
  dump("current-process-observations.json",observations);dump("input-inventory.json",dict(explicit_recovery=WATCH,original_complete_admission=module.WATCH))
  result=dict(status="PASS_EXPLICIT_1433_RECOVERY_SOURCE_AND_CURRENT_IDENTITY_OBSERVATIONS_ONLY",original_unknown_job="1a26a223f1e-10ced-ea55",historical_execution_outcome="unknown",original_future_launch_fenced=True,current_observations=len(observations),current_exact_process_matches=0,whole_original_controller_inverse=True,complete_controller_edits=1,unchanged_complete_function_bodies=sorted(current),controller_sha256=CONFIG["controller"]["sha256"],intent_sha256=CONFIG["intent"]["sha256"],source_sha256=module.SOURCE,functions=1433,units=27,source_inputs=len(proof["inputs"]),complete_admission_input_files=len(module.WATCH),outer_timeout_seconds=3600,per_tool_seconds=120,cpu_quota_percent=200,memory_max_bytes=4294967296,compiler_executed=False,native_executed=False,Torch_executed=False,replacement_launched=False,behavior_qualification_transferred=False,seconds=time.monotonic()-start)
  dump("report.json",result);print(json.dumps(result,sort_keys=True),flush=True)
 except BaseException:
  dump("failure.json",dict(status="FAIL_RECOVERY_SOURCE_ONLY",traceback=traceback.format_exc(),compiler_executed=False,native_executed=False,replacement_launched=False));raise
if __name__=="__main__":main()
