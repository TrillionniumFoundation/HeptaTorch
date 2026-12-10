#!/usr/bin/env python3
"""Diagnostic census of 244 unchanged frozen cases; never grants qualification."""
import argparse,fcntl,hashlib,importlib.util,json,os,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
FROZEN_PRODUCER="777119c3f7fdbe2cba5015642b3b4dcb568053a2c243923963755ad11d38d38d"
def load():
 path=HERE.parent/'qualify.py';raw=path.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==FROZEN_PRODUCER
 spec=importlib.util.spec_from_file_location("mixed_frozen_diagnostic_producer",path)
 mod=importlib.util.module_from_spec(spec);sys.modules[spec.name]=mod
 exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),mod.__dict__)
 return mod
def main():
 parser=argparse.ArgumentParser(description=__doc__)
 for name in ("build","second-build","output","oracle-lock"):
  parser.add_argument("--"+name,type=lambda x:Path(x).resolve(),required=True)
 for name in ("expected-first-build-sha256","expected-second-build-sha256","expected-qualifier-sha256","expected-source-contract-sha256"):
  parser.add_argument("--"+name,required=True)
 args=parser.parse_args();p=load();state=None;native=None;processes=[];rows=[];finished=False;started=time.monotonic()
 try:
  state=p.admit(args);strict,q,ctx=state["strict"],state["q"],state["ctx"]
  selfpath=Path(__file__).resolve();raw=selfpath.read_bytes();digest=p.sha(raw)
  snapshot=args.output/'source-inputs'/ (digest+'.bin')
  if snapshot.exists():assert snapshot.read_bytes()==raw
  else:
   with snapshot.open('xb') as f:f.write(raw)
   snapshot.chmod(0o400)
  state["sources"][str(selfpath)]=dict(bytes=len(raw),sha256=digest,mode=selfpath.stat().st_mode&0o777,snapshot='source-inputs/'+digest+'.bin')
  p.dump(args.output/'source-input-manifest.json',state["sources"])
  plan=[r for r in state["cases"] if r["family"]=="matrix" and r["geometry"]["name"] in ("dense-singleton","direct-special17")]
  assert len(plan)==244 and len({r["graph"]["name"] for r in plan})==122
  p.dump(args.output/'diagnostic-plan.json',plan)
  with args.oracle_lock.open('a+b') as lock:
   fcntl.flock(lock.fileno(),fcntl.LOCK_EX)
   torch=strict.start_oracle(state,args.output);owners=q.Owners(args.output)
   Capture=q.capture_session_class(ctx["wire"])
   with (args.output/'reference.jsonl').open('x') as rf,(args.output/'outcomes.jsonl').open('x') as af:
    for ordinal,spec in enumerate(plan):
     native=Capture(args.build/'heptatorch',args.output/('native-%03d'%ordinal),owners)
     ctx["count"].initialize(ctx["prod"],ctx["wire"],native,ctx["Memory"],ctx["life"])
     expected=state["gate"].observe(torch,state,spec)
     rf.write(json.dumps(dict(spec=spec,expected=expected),sort_keys=True,allow_nan=False)+'\n');rf.flush()
     counters=p.new_counters();result=None;error=None;first=time.monotonic()
     try:
      result=state["gate"].execute(state,native,spec,expected,counters)
      status="CASE_PASS_UNCHANGED_COMPLETE_GATE"
     except Exception:
      error=traceback.format_exc();status="CASE_FAIL_UNCHANGED_COMPLETE_GATE"
     strict.finish_session(native,ctx,args.output,processes,
       "diagnostic-mixed1052" if error is None else "failed-diagnostic-mixed1052",spec["index"],int(error is None))
     native=None
     record=dict(ordinal=ordinal,original_index=spec["index"],graph=spec["graph"]["name"],
       geometry=spec["geometry"]["name"],status=status,error=error,result=result,numerical_checks=counters,
       seconds=time.monotonic()-first,process=processes[-1])
     af.write(json.dumps(record,sort_keys=True,allow_nan=False)+'\n');af.flush()
     rows.append({k:v for k,v in record.items() if k not in ("result","numerical_checks")})
     if ordinal%12==0 or ordinal+1==len(plan):
      print(json.dumps(dict(stage="unchanged-diagnostic-census",completed=ordinal+1,total=244,
        failures=sum(r["error"] is not None for r in rows),last_index=spec["index"]),sort_keys=True),flush=True)
    custody=strict.finish_oracle(state,args.output);finished=True
  assert len(rows)==len(processes)==244
  counts={}
  for row in rows:
   key=row["error"].strip().splitlines()[-1] if row["error"] else "PASS"
   counts[key]=counts.get(key,0)+1
  report=dict(schema="heptatorch.integrated1052-mixed.diagnostic-census.v1",
   status="DIAGNOSTIC_COMPLETE_NO_QUALIFICATION",cases=244,graphs=122,
   passed=sum(row["error"] is None for row in rows),failed=sum(row["error"] is not None for row in rows),
   unchanged_frozen_gate_sha256=state["own"]["inputs"]["gate.py"],unchanged_frozen_case_source_sha256=p.CASES,
   source_sha256=p.SOURCE,native_sha256=state["profile"]["native_sha256"],failure_classes=counts,
   outcomes_sha256=p.sha((args.output/'outcomes.jsonl').read_bytes()),
   reference_sha256=p.sha((args.output/'reference.jsonl').read_bytes()),
   native_processes_sha256=p.sha((args.output/'native-processes.json').read_bytes()),
   source_input_manifest_sha256=p.sha((args.output/'source-input-manifest.json').read_bytes()),
   native_processes=processes,reference_custody=custody,owner_files=owners.records,
   native_executed=True,Torch_executed=True,numerical_qualification_transferred=False,
   full_1092_qualification=False,full_pytorch_rewrite_complete=False,seconds=time.monotonic()-started)
  p.dump(args.output/'report.json',report)
  print(json.dumps({k:v for k,v in report.items() if k not in ("native_processes","owner_files")},sort_keys=True),flush=True)
 except BaseException:
  failure=traceback.format_exc();cleanup=[]
  if state is not None:
   if native is not None:
    try:state["strict"].finish_session(native,state["ctx"],args.output,processes,"diagnostic-infrastructure-failure",-1,0)
    except BaseException:cleanup.append(traceback.format_exc())
   if not finished:
    try:state["strict"].finish_oracle(state,args.output)
    except BaseException:cleanup.append(traceback.format_exc())
  if args.output.exists():
   p.dump(args.output/'failure.json',dict(status="DIAGNOSTIC_INFRASTRUCTURE_FAIL",traceback=failure,cleanup_errors=cleanup,completed=len(rows),native_processes=processes))
  raise
if __name__=="__main__":main()
