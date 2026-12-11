#!/usr/bin/env python3
"""Bounded profiling of frozen common1217 source routines; grants no validation credit."""
import cProfile,hashlib,importlib.util,json,pstats,signal,sys,time,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");D=B/"HeptaTorch/tools/current_runtime/integrated_activation1217_common";O=B/"common1217-source-performance-diagnostic-v1"
P="9826d22e29e3781afbf7c235df5359de7b196c5d62f70fd509f0205da8604e3a";C="af2e7ec680d2c60e7c89665e484d422b41ce7943cb48b6b45f263f61e033bae4";S="00c1e41e006c12cd4807a5513a0a2e50f0e5030bcf22a095f4ca736c2c11b084";A="9e65a4c25fd460a340ff76867eb41c07ae8d00bc1a04f8c4c5bd77ad73d6fe36"
sha=lambda b:hashlib.sha256(b).hexdigest()
def need(x,m):
 if not x:raise ValueError(m)
def save(p,v):
 with p.open("x")as f:json.dump(v,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
class DiagnosticDeadline(Exception):pass
def alarm(sig,frame):raise DiagnosticDeadline("diagnostic sample budget120s; not an acceptance gate")
def main():
 need(sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"pure unoptimized source diagnostic")
 raw=(D/"project.py").read_bytes();need(sha(raw)==P and sha((D/"source-contract.json").read_bytes())==C,"frozen full project and contract")
 parent=(B/"view-saved1177-source-v1/source-only-v1/sealed/aggregate.hepta").read_bytes();candidate=(B/"common1217-composition-draft-v1/aggregate.hepta").read_bytes()
 need(sha(parent)==A and sha(candidate)==S,"complete unchanged source inputs")
 O.mkdir(parents=True,exist_ok=False);sp=importlib.util.spec_from_file_location("root_common1217_bounded_diagnostic",D/"project.py");p=importlib.util.module_from_spec(sp);sys.modules[sp.name]=p;exec(compile(raw,str(D/"project.py"),"exec",dont_inherit=True,optimize=0),p.__dict__)
 signal.signal(signal.SIGALRM,alarm);rows=[]
 for name,fn in [("verify_inputs",p.verify_inputs),("compose",lambda:p.compose(parent)),("generic_parse",lambda:p.generic_parse(candidate))]:
  pr=cProfile.Profile();start=time.monotonic();state="completed";failure=None;value=None
  print(json.dumps(dict(stage=name,state="sample_start",diagnostic_limit_seconds=120)),flush=True)
  try:
   signal.setitimer(signal.ITIMER_REAL,120);pr.enable();value=fn()
  except BaseException as e:
   state="sample_budget_reached" if isinstance(e,DiagnosticDeadline) else "error";failure=traceback.format_exc()
  finally:
   pr.disable();signal.setitimer(signal.ITIMER_REAL,0)
  elapsed=time.monotonic()-start;pr.dump_stats(str(O/(name+".pstats")));stats=pstats.Stats(pr);counts=[]
  for (filename,line,function),(primitive,total,selftime,cumulative,callers) in stats.stats.items():
   counts.append(dict(file=filename,line=line,function=function,primitive_calls=primitive,total_calls=total,self_seconds=selftime,cumulative_seconds=cumulative))
  counts.sort(key=lambda x:x["cumulative_seconds"],reverse=True)
  row=dict(stage=name,state=state,seconds=elapsed,traceback=failure,top_cumulative=counts[:45],top_self=sorted(counts,key=lambda x:x["self_seconds"],reverse=True)[:20],total_profile_functions=len(counts),native_executed=False,validation_credit_granted=False)
  save(O/(name+".json"),row);rows.append(dict(stage=name,state=state,seconds=elapsed,report_sha256=sha((O/(name+".json")).read_bytes())))
  print(json.dumps(rows[-1],sort_keys=True),flush=True)
 need(sha((D/"project.py").read_bytes())==P and sha((D/"source-contract.json").read_bytes())==C,"frozen verifier unchanged after diagnostics")
 report=dict(status="COMPLETE_DIAGNOSTIC_ONLY",source_sha256=S,project_sha256=P,source_contract_sha256=C,stages=rows,native_executed=False,source_validation_pass_granted=False,full_pytorch_rewrite_complete=False)
 save(O/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
