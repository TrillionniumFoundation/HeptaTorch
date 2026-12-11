#!/usr/bin/env python3
"""Check exact source/runtime admission and unchanged original 462-case predicates; no runtime execution."""
import argparse,ast,copy,hashlib,json,stat,sys,time,traceback,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
PROFILE_SHA="c5a010fc9f018abc1d14677d2f5324cf3b7ceb1c4f466ccb8fd356e4f8d6c4a3"
RUN_SHA="1660976035cd7330ac8d9b4634cec0d51f0796d1ba4ab3f50c54ba74039a2cbc"
sha=lambda b:hashlib.sha256(b).hexdigest()
def need(x,message):
 if not x:raise ValueError(message)
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def emit(path,value):
 with Path(path).open("xb")as f:f.write(enc(value))
def load(path,pin,name):
 raw=Path(path).read_bytes();need(sha(raw)==pin,"complete source checker input")
 m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def main():
 a=argparse.ArgumentParser(description=__doc__)
 a.add_argument("--output",type=Path,required=True);a.add_argument("--expected-contract-sha256",required=True)
 a.add_argument("--local-only",action="store_true");args=a.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and "torch" not in sys.modules,"pure exact source process")
 out=args.output;out.mkdir(parents=True,exist_ok=False);started=time.monotonic()
 report=dict(schema="heptatorch.logsoftmax1257.original-forward-nograd.source-check.v1",status="RUNNING",native_executed=False,
             Torch_executed=False,compiler_executed=False,cold_started=False,numerical_qualification_transferred=False)
 inputs={}
 try:
  p=load(HERE/"source_profile.py",PROFILE_SHA,"logsoftmax1257_full_runtime_source_profile")
  def bind(path,pin=None):
   path=Path(path);raw=p.read(path,pin);need(path not in inputs or inputs[path]==raw,"same full physical input");inputs[path]=raw;return raw
  class Inputs:
   def __init__(self):self.files={}
   def bind(self,path,expected=None):
    raw=bind(path,expected);self.files[str(path)]=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(Path(path).stat().st_mode));return raw
  contract=bind(HERE/"source-contract.json",args.expected_contract_sha256);c=p.verify_framework(bind)
  q=load(HERE/"run.py",RUN_SHA,"logsoftmax1257_original_forward_gate")
  old=bind(HERE/"origin/run.py");new=bind(HERE/"run.py",RUN_SHA)
  def functions(raw):
   text=raw.decode();lines=text.splitlines(keepends=True)
   return {n.name:"".join(lines[n.lineno-1:n.end_lineno]).encode()for n in ast.parse(text).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
  of,nf=functions(old),functions(new)
  need(set(of)==set(nf) and all(of[n]==nf[n]for n in of if n not in {"profile","qualify","main"}),"every unrelated whole original function unchanged")
  need(of["reference"]==nf["reference"] and of["Inputs"]==nf["Inputs"] and of["module"]==nf["module"],"entire strict original reference and input recorder")
  need(len(q.CASES)==462 and len({r["name"]for r in q.CASES})==462,"all original462 literal cases remain")
  source=bind(p.BUILD/"runtime.hepta",p.SOURCE);restored,inverse=p.recover_1247(source,bind)
  need(sha(restored)==p.BASE_SOURCE and inverse["whole_round_trip_exact"] is True,"actual new source both inverses")
  rejected=[]
  def rejects(label,fn):
   try:fn()
   except (ValueError,AssertionError,KeyError,TypeError):rejected.append(label);return
   raise ValueError("damaged control accepted: "+label)
  for key,value in (
   ("source_sha256","0"*64),("functions",1255),("functions",True),("build_directory","/invalid"),
   ("build_sha256","0"*64),("native_sha256","0"*64),("canonical800_sha256","0"*64),
   ("original_cases",461),("original_actual_autograd_cases",242),("original_protocol_controls",36),
   ("original_allocation_recoveries",2),("original_native_sessions",464),
   ("native_qualification_transferred",True),("native_execution_performed",True),
   ("full_pytorch_rewrite_complete",True),("publication_scope","PASS_NATIVE"),
   ("math_layer_backward_changed_functions",[])):
   bad=copy.deepcopy(c);bad[key]=value;rejects("contract "+key+" "+repr(value),lambda bad=bad:p.validate_contract_record(bad))
  bad=copy.deepcopy(c);del bad["canonical800_sha256"];rejects("contract missing exact source",lambda:p.validate_contract_record(bad))
  bad=copy.deepcopy(c);bad["unknown_native_credit"]=True;rejects("contract unknown field",lambda:p.validate_contract_record(bad))
  bad=copy.deepcopy(c);del bad["local_inputs"]["source_profile.py"];rejects("contract omitted verifier",lambda:p.validate_contract_record(bad))
  bad=copy.deepcopy(c);bad["original_test_inputs"]["tests/forward_nograd/native.py"]="0"*64;rejects("contract changed original numerical predicates",lambda:p.validate_contract_record(bad))
  contract_refusals=len(rejected)
  built=json.loads(bind(p.BUILD/"build.json",p.BUILD_SHA));p.validate_build_record(built)
  for key,value in (
   ("status","PASS"),("source_sha256",p.BASE_SOURCE),("native_sha256","0"*64),("functions",1247),
   ("compiler_sha256","0"*64),("linker_sha256","0"*64),("stack_inspector_sha256","0"*64),
   ("manifest_sha256","0"*64),("objects_reused",True),("all_inputs_unchanged",False),
   ("runtime_qualified",True),("historical_runtime_executed",True),("result_executable_executed",True),
   ("torch_executed",True),("link_exit",1)):
   bad=copy.deepcopy(built);bad[key]=value;rejects("build "+key,lambda bad=bad:p.validate_build_record(bad))
  for key,value in (("exit_code",1),("stdout_EOF",False),("stderr_EOF",False),("stderr_bytes",1),("timed_out",True)):
   bad=copy.deepcopy(built);bad["processes"][0][key]=value;rejects("compiler process "+key,lambda bad=bad:p.validate_build_record(bad))
  bad=copy.deepcopy(built);bad["units"].pop();rejects("missing physical unit",lambda:p.validate_build_record(bad))
  build_refusals=len(rejected)-contract_refusals
  for label,bad in (("parent source",restored),("truncated source",source[:-1]),("unknown prefix",b"\n"+source),
                    ("source represented as text",source.decode()),("changed helper source",source.replace(b"native_logsoftmax_lastdim_nan_sub",b"native_logsoftmax_lastdim_nan_bad",1))):
   rejects(label,lambda bad=bad:p.recover_1247(bad,bind))
  source_refusals=len(rejected)-contract_refusals-build_refusals
  report.update(source_sha256=p.SOURCE,functions=1257,native_sha256=p.IMAGE,actual_build_sha256=p.BUILD_SHA,
    original_cases=462,original_actual_autograd_cases=243,original_protocol_controls=37,original_allocation_recoveries=3,
    original_native_sessions=465,source_contract_sha256=sha(contract),whole_run_inverse=True,
    original_reference_native_cases_unchanged=True,contract_refusals=contract_refusals,build_refusals=build_refusals,
    source_refusals=source_refusals,controls=rejected,local_source_inverse=inverse)
  emit(out/"local-report.json",report)
  if not args.local_only:
   book=Inputs();actual,canonical,proof=p.admit(p.ROOT,p.BUILD,p.BUILD_SHA,book)
   need(actual==built and sha(canonical)==p.CANONICAL,"whole actual build and full800 source")
   with(out/"canonical800.hepta").open("xb")as f:f.write(canonical)
   emit(out/"source-proof.json",proof);report.update(complete800_inverse_executed=True,
       source_proof_sha256=sha(enc(proof)),actual_complete_build_reader_executed=True,
       canonical800_sha256=p.CANONICAL)
  else:report.update(complete800_inverse_executed=False,actual_complete_build_reader_executed=False)
  for path,raw in inputs.items():need(p.read(path)==raw,"all input bytes unchanged")
  manifest={str(path):dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(path.stat().st_mode))for path,raw in sorted(inputs.items(),key=lambda x:str(x[0]))}
  emit(out/"input-manifest.json",manifest)
  report.update(status="PASS_EXACT1257_RUNTIME_SOURCE_AND_FULL800_ONLY" if not args.local_only else "PASS_EXACT1257_RUNTIME_LOCAL_SOURCE_ONLY",
       input_files=len(inputs),input_manifest_sha256=sha(enc(manifest)),all_inputs_unchanged=True)
 except BaseException as error:
  report.update(status="FAIL",error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
  emit(out/"failure.json",report)
 report["elapsed_seconds"]=time.monotonic()-started;emit(out/"report.json",report)
 print(json.dumps({k:report.get(k)for k in ("status","source_sha256","functions","contract_refusals","build_refusals","source_refusals","input_files","complete800_inverse_executed","error")},sort_keys=True),flush=True)
 return 0 if report["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
