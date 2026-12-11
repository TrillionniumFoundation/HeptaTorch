#!/usr/bin/env python3
"""Compare complete actual input maps of unchanged commonV1 and explicit input-sharing V2."""
import hashlib,importlib.util,json,signal,sys,time,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");T=B/"HeptaTorch/tools/current_runtime";O=B/"common1217-input-sharing-full-differential-v1"
OLD=T/"integrated_activation1217_common";NEW=T/"integrated_activation1217_common_inputs_v2"
OP="9826d22e29e3781afbf7c235df5359de7b196c5d62f70fd509f0205da8604e3a";OC="af2e7ec680d2c60e7c89665e484d422b41ce7943cb48b6b45f263f61e033bae4";NP="7867c67d06d1d57e087254cdfaca59b6f85b72eeb3e1e720dfb4ec4d6c09b219";NC="abd85099b8e8a64f6b65a91c7a90de70f5ec0c1f21687d0ada6b5f34efc43ce9"
sha=lambda b:hashlib.sha256(b).hexdigest()
def need(ok,m):
 if not ok:raise ValueError(m)
def save(path,value):
 with path.open("x")as f:json.dump(value,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def load(directory,pin,cpin,name):
 raw=(directory/"project.py").read_bytes();need(sha(raw)==pin and sha((directory/"source-contract.json").read_bytes())==cpin,"exact complete independently pinned verifier")
 sp=importlib.util.spec_from_file_location(name,directory/"project.py");p=importlib.util.module_from_spec(sp);sys.modules[name]=p;exec(compile(raw,str(directory/"project.py"),"exec",dont_inherit=True,optimize=0),p.__dict__);return p
def inventory(values):return [dict(path=str(p),bytes=len(b),sha256=sha(b))for p,b in sorted(values.items(),key=lambda x:str(x[0]))]
def limit(sig,frame):raise TimeoutError("independent whole-input differential exceeded5400s; no acceptance gate budget changed")
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12),"fixed isolated pure interpreter")
 O.mkdir(parents=True,exist_ok=False);stages=[]
 try:
  old=load(OLD,OP,OC,"root_common1217_original_input_differential");new=load(NEW,NP,NC,"root_common1217_shared_input_differential")
  signal.signal(signal.SIGALRM,limit);signal.setitimer(signal.ITIMER_REAL,5400)
  maps=[]
  for label,p in (("complete_original_common_inputs",old),("complete_shared_common_inputs",new)):
   print(json.dumps(dict(stage=label,state="starting",original_source_acceptance_budget_unchanged=1800)),flush=True);start=time.monotonic();values=p.verify_inputs();elapsed=time.monotonic()-start;maps.append(values)
   inv=inventory(values);save(O/(label+".json"),inv);row=dict(stage=label,seconds=elapsed,files=len(values),inventory_sha256=sha((O/(label+".json")).read_bytes()));stages.append(row);print(json.dumps(row,sort_keys=True),flush=True)
  before,after=maps;need(set(before)<=set(after),"all original input paths preserved")
  need(all(after[p]==b for p,b in before.items()),"every returned original full byte sequence identical")
  expected={NEW/n for n in new.LOCAL}|{NEW/"source-contract.json"}
  need(set(after)-set(before)==expected and len(expected)==22,"all and only22 explicitly new verifier files")
  for p,b in after.items():need(new.read(p)==b,"all complete oldandnew source bytes reread unchanged")
  graph=next(m for (path,pin,name),m in new._MODULES.items()if path==str(NEW/"input_graph.py"));g=graph.LAST_REPORT
  need(g["baseline_actual_executions"]==g["preserve_actual_executions"]==1 and g["baseline_full_byte_reread_reuses"]==5 and g["softmin_full_byte_reread_reuses"]==1 and g["complete_producer_functions_executed"]==6,"all actual input-DAG execution counts")
  signal.setitimer(signal.ITIMER_REAL,0)
  report=dict(status="PASS_COMPLETE_ORIGINAL_AND_SHARED_INPUT_MAP_BYTE_EQUALITY",old_project_sha256=OP,old_contract_sha256=OC,new_project_sha256=NP,new_contract_sha256=NC,original_files=len(before),new_files=len(after),exact_new_verifier_files=len(expected),all_original_full_bytes_equal=True,all_inputs_unchanged=True,stages=stages,input_graph=g,old_source_timeout_retained=True,original_source_stage_timeout_seconds=1800,native_executed=False,source_acceptance_granted=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
  save(O/"report.json",report);print(json.dumps({k:report[k]for k in ("status","original_files","new_files","exact_new_verifier_files")},sort_keys=True),flush=True)
 except BaseException:
  signal.setitimer(signal.ITIMER_REAL,0);save(O/"failure.json",dict(status="FAIL_DIFFERENTIAL",traceback=traceback.format_exc(),stages=stages,native_executed=False,source_acceptance_granted=False));raise
if __name__=="__main__":main()
