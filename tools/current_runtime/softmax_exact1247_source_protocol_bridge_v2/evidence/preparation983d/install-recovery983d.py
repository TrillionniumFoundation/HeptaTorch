#!/usr/bin/env python3
"""Prepare the separate9794 proof bridge, retaining every unknown9428 source byte."""
import argparse,copy,hashlib,importlib.util,json,stat,sys,traceback,types
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime"
PAYLOAD=B/"continuation-inputs/exact1247-source-recovery-bridge-payload-v2.json"
PIN="e8ea1942a9fc41d096f448df67560027424bc3ab0574566d2d7eed0520d4ec7c"
OUT=B/"exact1247-source-proof-bridge-preparation-v2-recovery-v1"
WATCH={}
def need(ok,message):
 if not ok:raise AssertionError("source-recovery bridge preparation: "+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,pin=None):
 a=path.lstat();need(path.is_absolute()and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode)and a.st_nlink==1,"canonical regular single-link input")
 raw=path.read_bytes();z=path.lstat();keys=("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")
 need(tuple(getattr(a,k)for k in keys)==tuple(getattr(z,k)for k in keys)and len(raw)==a.st_size and(pin is None or sha(raw)==pin),"whole stable input")
 row=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(a.st_mode));need(str(path)not in WATCH or WATCH[str(path)]==row,"one unchanged source identity");WATCH[str(path)]=row;return raw
def write(path,raw,mode=0o600):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(raw)
 path.chmod(mode)
def load(path,pin,name):
 raw=read(path,pin);sp=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(sp);sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def main():
 need(sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and Path.cwd()==R,"fixed pure3.12")
 need(not OUT.exists(),"fresh independent evidence");OUT.mkdir()
 rows=[]
 try:
  payload=json.loads(read(PAYLOAD,PIN));target=Path(payload["directory"]);old=Path(payload["original_directory"])
  need(payload["schema"]=="heptatorch.exact1247.source-recovery-bridge-preparation.v2"
   and target==T/"softmax_exact1247_source_protocol_bridge_v2"and old==T/"softmax_exact1247_source_protocol_bridge_v1"
   and not target.exists(),"fresh separate v2 bridge")
  need(payload["source_contract_generated"]is payload["source_completion_generated"]is False and payload["original_math_source_unchanged"]is True,"no source completion in preparation")
  need(set(payload["original_files"])=={"project.py","completion.py","adapter_controls.py","seal.py","README.md","derivation.json","origin/project.py","origin/adapter_controls.py"},"all eight frozen original files")
  for name,row in payload["original_files"].items():
   raw=read(old/name,row["sha256"]);need(len(raw)==row["bytes"]and stat.S_IMODE((old/name).stat().st_mode)==row["mode"],"all original complete bytes and modes")
  files={}
  for row in payload["files"]:
   name=row["path"];path=Path(name);raw=row["text"].encode()
   need(not path.is_absolute()and ".."not in path.parts and name not in files and len(raw)==row["bytes"]and sha(raw)==row["sha256"],"one complete safe source role")
   if name.endswith(".py"):compile(raw,str(target/path),"exec",dont_inherit=True,optimize=0)
   files[name]=raw
  need(len(files)==18 and "source-completion.json"not in files and "source-contract.json"not in files,"only the18 source roles")
  for row in payload["files"]:write(target/row["path"],files[row["path"]],row["mode"])
  project_pin=next(r["sha256"]for r in payload["files"]if r["path"]=="project.py")
  p=load(target/"project.py",project_pin,"exact1247_actual_recovery_bridge_preparation")
  p.parent_contract();legacy=p.verify_derivation()
  rb=load(target/"rebinding.py",p.REBINDING,"exact1247_actual_source_rebinding_controls")
  positive=rb.check(p)
  need(positive["files"]==8 and positive["actual_source_completion_admitted"]is False,"actual immediate whole8-file source inverse")
  old_wrapper=B/"continuation-inputs/run-softmax-exact1247-source-v2.py"
  old_code=read(old_wrapper,"e579142644140256ada51a8cc828a37f223d68c9dfe950399c37100c8ef03abf")
  new_code=read(p.CONTROLLER,p.CONTROLLER_SHA)
  need(new_code.count(b"softmax-exact1247-source-v2/recovery-v1")==1
   and new_code.replace(b"softmax-exact1247-source-v2/recovery-v1",b"softmax-exact1247-source-v2/formal-v1",1)==old_code,"complete recovery controller inverse changes only the output path")
  baseline=json.loads(files["source-rebinding.json"])
  mutations=[]
  for key,value in(
   ("old_job_id",p.SOURCE_JOB),("new_job_id","1a2654939e4-10ced-9428"),
   ("new_controller",str(old_wrapper)),("new_controller_sha256","e579142644140256ada51a8cc828a37f223d68c9dfe950399c37100c8ef03abf"),
   ("new_output",str(B/"softmax-exact1247-source-v2/formal-v1")),("source_sha256","0"*64),
   ("functions",1246),("functions",True),("old_unknown_result_used",True),
   ("native_executed",True),("numerical_qualification_transferred",True)):
   value2=copy.deepcopy(baseline);value2[key]=value;mutations.append((key+"-"+repr(value),value2))
  for key in("new_job_id","new_controller_sha256","new_output"):
   bad=copy.deepcopy(baseline);bad.pop(key);mutations.append(("missing-"+key,bad))
  bad=copy.deepcopy(baseline);bad["extra_fallback_job"]="1a2654939e4-10ced-9428";mutations.append(("unknown-fallback-key",bad))
  bad=copy.deepcopy(baseline);bad["files"].pop("completion.py");mutations.append(("missing-whole-completion-source",bad))
  bad=copy.deepcopy(baseline);bad["files"]["project.py"]["original_sha256"]="0"*64;mutations.append(("wrong-previous-project",bad))
  bad=copy.deepcopy(baseline);bad["files"]["project.py"]["derived_sha256"]="0"*64;mutations.append(("wrong-current-project",bad))
  bad=copy.deepcopy(baseline);bad["files"]["project.py"]["edits"]=[];mutations.append(("lost-immediate-project-inverse",bad))
  bad=copy.deepcopy(baseline);bad["files"]["project.py"]["derived_bytes"]-=1;mutations.append(("truncated-whole-source-length",bad))
  for label,bad in mutations:
   shadow=types.SimpleNamespace(**vars(p));body=enc(bad)
   def bound(path,pin=None,body=body):
    if Path(path)==target/"source-rebinding.json":
     need(pin is None,"the source helper reads a whole externally pinned declaration");return body
    return p.read(path,pin)
   shadow.read=bound;rejected=False
   try:rb.check(shadow)
   except (AssertionError,KeyError,ValueError,TypeError)as e:
    rejected=True;rows.append(dict(label=label,type=type(e).__name__,message=str(e)))
   need(rejected,"actual source rebinding accepted corrupt metadata "+label)
  need(len(rows)==20,"all20 explicit recovery-source refusal controls")
  # Execute the unchanged sealer entry with deliberately invalid external
  # completion digests. It must never create a declaration from pending work.
  seal_pin=next(r["sha256"]for r in payload["files"]if r["path"]=="seal.py")
  sealer=load(target/"seal.py",seal_pin,"exact1247_recovery_sealer_no_unknown_completion")
  denied=OUT/"must-not-create-seal-report.json";prior_argv=sys.argv
  sys.argv=[str(target/"seal.py"),"--expected-project-sha256",project_pin,
   "--expected-source-report-sha256","0"*64,"--expected-source-terminal-sha256","0"*64,
   "--expected-source-output-sha256","0"*64,"--output",str(denied)]
  refused=False
  try:sealer.main()
  except (AssertionError,FileNotFoundError,ValueError,KeyError)as e:
   refused=True;rows.append(dict(label="sealer-refuses-unbound-real-completion",type=type(e).__name__,message=str(e)))
  finally:sys.argv=prior_argv
  need(refused and not denied.exists()and not(target/"source-completion.json").exists()and not(target/"source-contract.json").exists(),"unknown actual completion creates no declaration")
  for row in payload["files"]:need(read(target/row["path"],row["sha256"])==files[row["path"]],"all prepared new full sources unchanged")
  for name,row in payload["original_files"].items():read(old/name,row["sha256"])
  need("torch"not in sys.modules,"no Torch")
  report=dict(status="PREPARED_RECOVERY9794_BRIDGE_FULL_BYTE_INVERSES_AND21_REFUSALS_ONLY",
   new_source_job_id=p.SOURCE_JOB,source_sha256=p.SOURCE,functions=p.FUNCTIONS,
   project_sha256=project_pin,completion_verifier_sha256=p.COMPLETION,rebinding_verifier_sha256=p.REBINDING,
   prepared_files=len(files),entire_previous_bridge_files=8,legacy_bridge_inverse_files=len(legacy["files"]),
   complete_recovery_controller_inverse=True,source_rebinding_refusals=20,unknown_completion_seal_refusals=1,
   controls=rows,source_inputs=WATCH,all_old_and_new_inputs_unchanged=True,
   original_tuple11_and_proof40_controls_unchanged=True,original_tuple11_and_proof40_controls_executed=False,
   actual9794_source_completion_admitted=False,source_contract_created=False,source_completion_created=False,
   fresh800_inverse_executed=False,compiler_executed=False,cold_started=False,native_executed=False,Torch_executed=False)
  write(OUT/"report.json",enc(report));print(json.dumps({k:v for k,v in report.items()if k not in("controls","source_inputs")},sort_keys=True),flush=True)
 except BaseException:
  write(OUT/"failure.json",enc(dict(status="FAIL_RECOVERY_BRIDGE_PREPARATION",traceback=traceback.format_exc(),controls=rows,native_executed=False,cold_started=False)));raise
if __name__=="__main__":main()
