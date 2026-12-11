#!/usr/bin/env python3
"""Original47 + scoped sharing refusal controls and two independent complete source profiles."""
import argparse,ast,copy,hashlib,json,os,stat,subprocess,sys,time,traceback,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
PROFILE_SHA="f8db9027b1140f0d31a0275b6c5580ace0e61cbce0db516f9b87a0a96622f63c"
RUN_SHA="67c576c1a10ecc6c7901ddb2042cf4251755f8335e70108a98896b358f138760"
ORIGINAL_CONTROLS="17d2908ca6d74e29a3144feef818b51894259f50a64b998ef4ffce505394c69b"
sha=lambda b:hashlib.sha256(b).hexdigest()
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def need(ok,message):
 if not ok:raise ValueError(message)
def emit(path,value):
 with Path(path).open("xb")as f:f.write(enc(value))
def raw_emit(path,value):
 with Path(path).open("xb")as f:f.write(value)
def load(path,pin,name):
 raw=Path(path).read_bytes();need(sha(raw)==pin,"complete pinned source module")
 m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def functions(raw):
 lines=raw.decode().splitlines(keepends=True)
 return{n.name:"".join(lines[n.lineno-1:n.end_lineno]).encode()for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def child(argv,out,label,budget):
 start=time.monotonic();p=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 timed=False
 try:stdout,stderr=p.communicate(timeout=budget)
 except subprocess.TimeoutExpired:
  timed=True;p.kill();stdout,stderr=p.communicate()
 raw_emit(out/(label+".stdout"),stdout);raw_emit(out/(label+".stderr"),stderr)
 result=dict(argv=argv,pid=p.pid,started=True,exit_code=p.returncode,stdout_bytes=len(stdout),stderr_bytes=len(stderr),
 stdout_sha256=sha(stdout),stderr_sha256=sha(stderr),stdout_EOF=True,stderr_EOF=True,timed_out=timed,
 elapsed_seconds=time.monotonic()-start,timeout_seconds=budget)
 emit(out/(label+"-process.json"),result)
 need(p.returncode==0 and not timed and stderr==b"","actual independent source-control child passed "+label)
 return result
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--output",type=Path,required=True)
 ap.add_argument("--expected-contract-sha256",required=True);ap.add_argument("--local-only",action="store_true")
 a=ap.parse_args();need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 and not sys.flags.optimize and "torch"not in sys.modules,"pure isolated complete-source process")
 out=a.output;out.mkdir(parents=True,exist_ok=False);began=time.monotonic()
 report=dict(schema="heptatorch.logsoftmax1257.scoped-input-runtime-source-check.v2",status="RUNNING",
 native_executed=False,Torch_executed=False,compiler_executed=False,cold_started=False,
 native_qualification_transferred=False,original_runtime_deadline_seconds=1800,original_reference_deadline_seconds=300,
 source_admission_moved_outside_runtime_deadline=False)
 inputs={}
 try:
  p=load(HERE/"source_profile.py",PROFILE_SHA,"logsoftmax1257_scoped_source_profile")
  def bind(path,pin=None):
   path=Path(path);raw=p.read(path,pin);need(path not in inputs or inputs[path]==raw,"complete unchanged physical source")
   inputs[path]=raw;return raw
  contract=bind(HERE/"source-contract.json",a.expected_contract_sha256);c,old,baseline=p.verify_framework(bind)
  q=load(HERE/"run.py",RUN_SHA,"logsoftmax1257_original_complete_gate_with_scoped_inputs")
  original=bind(HERE/"origin/run.py",p.ORIGINAL_RUN);new=bind(HERE/"run.py",RUN_SHA)
  of,nf=functions(original),functions(new)
  need(set(of)==set(nf)and all(of[n]==nf[n]for n in of if n not in {"qualify","main"}),
       "every entire original function except explicit proof-record additions unchanged")
  need(of["profile"]==nf["profile"]and of["reference"]==nf["reference"]and of["Inputs"]==nf["Inputs"],
       "original profile, strict reference and recorder bodies unchanged")
  need(len(q.CASES)==462 and len({r["name"]for r in q.CASES})==462,"all original462 inputs")
  bind(p.ORIGIN/"source_controls.py",ORIGINAL_CONTROLS)
  processes=[]
  processes.append(child([sys.executable,"-I","-S","-B",str(p.ORIGIN/"source_controls.py"),
    "--expected-contract-sha256",p.ORIGINAL_CONTRACT,"--output",str(out/"original47"),"--local-only"],
    out,"original47",60))
  original_result=json.loads((out/"original47/report.json").read_bytes())
  need(original_result["status"]=="PASS_EXACT1257_RUNTIME_LOCAL_SOURCE_ONLY"
   and original_result["contract_refusals"]==21 and original_result["build_refusals"]==21
   and original_result["source_refusals"]==5 and original_result["complete800_inverse_executed"]is False,
   "all47 unchanged original production refusal controls")
  processes.append(child([sys.executable,"-I","-S","-B",str(HERE/"transaction_controls.py"),
    "--output",str(out/"transaction-controls")],out,"transaction-controls",60))
  controls=json.loads((out/"transaction-controls/report.json").read_bytes())
  need(controls["status"]=="PASS_SCOPED_INPUT_SHARING_REFUSAL_CONTROLS_ONLY"
    and controls["actual_refusals"]==26 and controls["positive_controls"]==3
    and all(r["refused"]is True for r in controls["refusals"]),"all26 original scoped-input refusals and3 positives")
  rejected=[]
  def refuse(label,fn):
   try:fn()
   except (ValueError,AssertionError,KeyError,TypeError):rejected.append(label);return
   raise ValueError("damaged scoped-source control accepted: "+label)
  for key,value in [
   ("schema","unknown"),("source_sha256","0"*64),("functions",1255),("functions",True),
   ("build_directory","/wrong"),("build_sha256","0"*64),("native_sha256","0"*64),("canonical800_sha256","0"*64),
   ("original_runtime_directory","/wrong"),("original_runtime_contract_sha256","0"*64),
   ("original_runtime_profile_sha256","0"*64),("original_runtime_run_sha256","0"*64),
   ("baseline_source_directory","/wrong"),("original_cases",461),("original_actual_autograd_cases",242),
   ("original_protocol_controls",36),("original_allocation_recoveries",2),("original_native_sessions",464),
   ("whole_runtime_timeout_seconds",1801),("reference_timeout_seconds",301),
   ("independent_complete_source_recomputations",1),("source_proof_results_cached",True),
   ("cross_profile_input_cache",True),("source_admission_moved_outside_runtime_deadline",True),
   ("native_execution_performed",True),("native_qualification_transferred",True),
   ("full_pytorch_rewrite_complete",True),("publication_scope","PASS_NATIVE")]:
   bad=copy.deepcopy(c);bad[key]=value;refuse("contract "+key+" "+repr(value),lambda bad=bad:p.validate_contract(bad))
  bad=copy.deepcopy(c);del bad["canonical800_sha256"];refuse("contract missing whole source",lambda:p.validate_contract(bad))
  bad=copy.deepcopy(c);bad["unknown_acceptance"]=True;refuse("contract unknown field",lambda:p.validate_contract(bad))
  bad=copy.deepcopy(c);bad["baseline_source_inputs"]["source-proof.json"]="0"*64;refuse("contract changed original proof",lambda:p.validate_contract(bad))
  bad=copy.deepcopy(c);del bad["local_inputs"]["source_profile.py"];refuse("contract omitted verifier",lambda:p.validate_contract(bad))
  bad=copy.deepcopy(c);bad["local_inputs"]["input_transaction.py"]="0"*64;refuse("contract changed fixed sharing engine",lambda:p.validate_contract(bad))
  bad=copy.deepcopy(c);bad["local_inputs"]["run.py"]="short";refuse("contract malformed whole runner pin",lambda:p.validate_contract(bad))
  contract_refusals=len(rejected)
  for label,dfile,nfile,ofile,oldkey,newkey in [
   ("whole_runner","run-derivation.json","run.py","origin/run.py","old","new"),
   ("whole_engine","input-transaction-derivation.json","input_transaction.py","origin/input_transaction.py","before","after"),
   ("whole_controls","transaction-controls-derivation.json","transaction_controls.py","origin/transaction_controls.py","old","new")]:
   d=p.decode(bind(HERE/dfile));n=bind(HERE/nfile);o=bind(HERE/ofile)
   need(p.inverse(n,o,d,oldkey,newkey)is True,"actual complete source inverse "+label)
   refuse(label+" changed actual derived bytes",lambda n=n,o=o,d=d,oldkey=oldkey,newkey=newkey:p.inverse(n+b"\n",o,d,oldkey,newkey))
   bad=copy.deepcopy(d);bad["edits"].pop()
   refuse(label+" omitted whole-source edit",lambda n=n,o=o,bad=bad,oldkey=oldkey,newkey=newkey:p.inverse(n,o,bad,oldkey,newkey))
   bad=copy.deepcopy(d);bad["edits"][0][newkey]+="#unrecognized"
   refuse(label+" changed explicit inverse anchor",lambda n=n,o=o,bad=bad,oldkey=oldkey,newkey=newkey:p.inverse(n,o,bad,oldkey,newkey))
  inverse_refusals=len(rejected)-contract_refusals
  refuse("valid-shape wrong runner SHA rejected by physical capture",lambda:p.capture(bind,HERE/"run.py","0"*64))
  report.update(source_sha256=p.SOURCE,functions=1257,native_sha256=p.IMAGE,actual_build_sha256=p.BUILD_SHA,
   source_contract_sha256=sha(contract),all47_original_refusals=True,original_contract_refusals=21,
   original_build_refusals=21,original_source_refusals=5,scoped_input_refusals=26,scoped_input_positives=3,
   new_contract_refusals=contract_refusals,new_whole_inverse_refusals=inverse_refusals,
   new_actual_capture_refusals=1,controls=rejected,processes=processes,
   entire_original_runner_inverse=True,all_original_numeric_reference_and_physical_predicates_unchanged=True)
  emit(out/"local-report.json",report)
  books=[];profiles=[]
  if not a.local_only:
   for index in range(2):
    started=time.monotonic();book=q.Inputs()
    actual=q.profile(p.ROOT,p.BUILD,p.BUILD_SHA,book);book.finish()
    need(actual==json.loads(p.read(p.BUILD/"build.json",p.BUILD_SHA)),"same entire actual build receipt")
    need(book.candidate_source_inverse==json.loads(baseline["source-proof.json"])
         and book.candidate_canonical800==baseline["canonical800.hepta"],"actual independently recomputed whole original source")
    if books:
     need(book is not books[0]and book.source_input_transaction is not books[0].source_input_transaction
      and book.source_input_transaction.snapshots is not books[0].source_input_transaction.snapshots,
      "fresh second input transaction executes all original source checkers")
     need(book.source_input_sharing==books[0].source_input_sharing
      and book.candidate_source_inverse==books[0].candidate_source_inverse
      and book.files==books[0].files,"two complete independent original profiles exactly agree")
    d=out/("profile-%d"%(index+1));d.mkdir()
    raw_emit(d/"canonical800.hepta",book.candidate_canonical800)
    emit(d/"source-proof.json",book.candidate_source_inverse);emit(d/"input-manifest.json",book.files)
    emit(d/"input-transaction.json",book.source_input_diagnostics);emit(d/"input-sharing.json",book.source_input_sharing)
    elapsed=time.monotonic()-started
    item=dict(index=index+1,seconds=elapsed,source_proof_sha256=sha(enc(book.candidate_source_inverse)),
     canonical800_sha256=sha(book.candidate_canonical800),input_manifest_sha256=sha(enc(book.files)),
     input_files=len(book.files),source_input_seconds=book.source_input_seconds,
     input_transaction_sha256=sha(enc(book.source_input_diagnostics)),
     input_sharing_sha256=sha(enc(book.source_input_sharing)),independent_complete800_recomputed=True)
    profiles.append(item);books.append(book)
    print(json.dumps(dict(stage="actual-independent-complete-source-profile",**item),sort_keys=True),flush=True)
   need(time.monotonic()-began<1800,"both complete independent profiles and all source controls inside unchanged1800 bound")
   for book in books:book.finish()
  for path,raw in inputs.items():need(p.read(path)==raw,"all captured framework bytes unchanged")
  allinputs={str(path):dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(path.stat().st_mode))for path,raw in inputs.items()}
  for book in books:
   for path,row in book.files.items():
    need(path not in allinputs or allinputs[path]==row,"complete union of actual input identities");allinputs[path]=row
  emit(out/"input-manifest.json",allinputs)
  report.update(status="PASS_ORIGINAL1257_RUNTIME_SCOPED_INPUT_LOCAL_SOURCE_ONLY"if a.local_only else"PASS_ORIGINAL1257_RUNTIME_SCOPED_INPUT_TWO_FULL_SOURCE_PROFILES_ONLY",
   profiles=profiles,independent_complete_source_recomputations=len(profiles),input_files=len(allinputs),
   input_manifest_sha256=sha(enc(allinputs)),all_inputs_unchanged=True,
   runtime_qualification_granted=False)
 except BaseException as e:
  report.update(status="FAIL",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
  emit(out/"failure.json",report)
 report["elapsed_seconds"]=time.monotonic()-began;emit(out/"report.json",report)
 print(json.dumps({k:report.get(k)for k in("status","source_sha256","independent_complete_source_recomputations","input_files","elapsed_seconds","error")},sort_keys=True),flush=True)
 return 0 if report["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
