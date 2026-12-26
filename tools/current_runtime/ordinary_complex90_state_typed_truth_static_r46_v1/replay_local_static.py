#!/usr/bin/env python3
"""Reconstruct the complete complex-state/truth source and replay fixed records."""
import argparse,hashlib,json,os,pathlib,subprocess,sys,types
ROOT=pathlib.Path(__file__).resolve().parent
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def load(n,p):
 m=types.ModuleType(n);m.__file__=str(p);sys.modules[n]=m;exec(compile(p.read_bytes(),str(p),"exec"),m.__dict__);return m
def put(root,n,b):
 p=root/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 need(p.read_bytes()==b and p.stat().st_nlink==1,"complete output");return pin(b)
def tree(root):
 out={}
 for p in sorted(root.rglob("*")):
  need(not p.is_symlink(),"no symlink in assembly")
  if p.is_file():need(p.stat().st_nlink==1,"single regular member");out[p.relative_to(root).as_posix()]=p.read_bytes()
 return out
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--output",required=True,type=pathlib.Path);ap.add_argument("--base-assembly",type=pathlib.Path)
 for n in("all64","mean","marker","bridge"):ap.add_argument("--"+n+"-package",type=pathlib.Path)
 args=ap.parse_args();out=args.output.resolve();need(not out.exists()and out!=ROOT and ROOT not in out.parents,"new output outside package")
 D=load("complex_portable_data",ROOT/"PORTABLE_DATA.py").Data(ROOT);D.verify_files();D.all_artifacts();boundary=D.obj("PACKAGE_BOUNDARY.json")
 pending=[];started=[]
 def audit(ev,a):
  if ev=="import"and(a[0]=="torch"or str(a[0]).startswith("torch.")):raise RuntimeError("static package cannot import Torch")
  if ev=="subprocess.Popen":
   need(len(pending)==1 and a[0]==pending[0][0]and list(a[1])==pending[0],"only original pinned source-only assembly")
   started.append(list(a[1]))
  elif ev in("os.system","os.fork","os.forkpty")or ev.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("static package has no native or network")
 sys.addaudithook(audit);out.mkdir(parents=True)
 parent_run=None
 if args.base_assembly is None:
  entry=out/"original-bridge-entry"
  for n in sorted(x[len("parent-entry/"):]for x in D.index if x.startswith("parent-entry/")):put(entry,n,D.raw("parent-entry/"+n))
  destination=out/"reconstructed-bridge8";cmd=[sys.executable,"-I","-B","-S",str(entry/"assemble_current.py"),"--output",str(destination)]
  for n,spec in boundary["parent_packages"].items():
   path=(getattr(args,n+"_package")or ROOT.parent/spec["directory"]).resolve()
   for rel,p in spec["files"].items():need(pin((path/rel).read_bytes())==p,"exact published parent package "+n+"/"+rel)
   cmd.extend(["--"+n+"-package",str(path)])
  pending.append(cmd)
  try:
   p=subprocess.run(cmd,capture_output=True,timeout=1200,env=dict(os.environ,PYTHONDONTWRITEBYTECODE="1"))
  finally:pending.clear()
  put(out,"parent-assembly.stdout",p.stdout);put(out,"parent-assembly.stderr",p.stderr)
  need(p.returncode==0 and not p.stderr and len(started)==1,"original source-only parent entry CLI")
  parent_run=dict(argv=cmd,exit_code=p.returncode,stdout=pin(p.stdout),stderr=pin(p.stderr),report=pin((destination/"REPORT.json").read_bytes()),SOURCE_or_cold_executed=False)
 else:
  destination=args.base_assembly.resolve();need(destination.is_dir(),"provided exact base assembly");need(not started,"provided parent starts no child")
 source=tree(destination/"source82");client=tree(destination/"client14")
 base=D.obj("parent/source8.json")
 need({n:pin(b)for n,b in source.items()}==base["after"]and {n:pin(b)for n,b in client.items()}==base["client_after"],"whole exact published bridge8 source82/client14")
 A=load("complex_apply",ROOT/"APPLY_COMPLEX_STATE_TRUTH.py");z,clients,canonical,application=A.apply_to_source(source,client,ROOT)
 C=load("canonical_truth_apply",ROOT/"APPLY_CANONICAL_TRUTH.py");canonical_before={n:D.raw("canonical/before/"+n)for n in canonical};ca,cap=C.apply_client14(canonical_before,ROOT)
 need(ca==canonical,"independent canonical four-file application")
 V=load("complex_record_replay",ROOT/"REPLAY_RECORDED_EXECUTIONS.py");records=V.replay_records(D,z,clients,application,out/"offline-owner-reader")
 source11=None
 if boundary["actual_SOURCE11"]is not None:
  S=D.obj("source11/SOURCE_PROOF.json");need(S["after"]==application["source82"]and S["client_after"]==application["client14"]and S["limits"]==application["original14_limits"],"actual new SOURCE11 complete96 and limits")
  need(S["status"]=="PASS_SOURCE_ONLY"and (S["source_files"],S["client_files"],S["unit_count"],S["functions"],S["blocks"],S["instructions"],S["external_calls_after"])==(82,14,64,4415,44805,210106,24240),"actual eleven-obligation SOURCE endpoint")
  need(S["current_direct_semantic_revision"]and S["all_original14_limits_preserved"]and not S["historical_uncached_49_gate_completion_claimed"]and not S["missing_original_SOURCE_or_cold_receipts_recreated"]and not S["compiler_linker_native_or_Torch_executed"]and S["current_cold_completion"]is None,"actual new SOURCE boundary")
  obligations=("six_direct_donors","v8_four_phase_and_22_labels","all64_dead_parameters_and_alpha","final_mean_and_client_v4","final44_and_actual4405_inverses","current_full96_typed_owners","mean_omitted_backward_marker","complex_factory_finalizer_client_bridge","complex_leaf_requires_grad90","complex_existing_state","typed_scalar_truth")
  need(set(S["obligations"])==set(obligations),"all eleven original obligation labels")
  for n,e in S["obligations"].items():D.original("source11/obligations/"+n+".json",e)
  D.original("source11/ALL_SOURCE_INPUTS_AND_CURRENT_PHYSICAL_IDENTITIES.json",S["all_inputs"])
  D.original("source11/ORIGINAL_UNAVAILABLE_HISTORY_AND_NEW_OBLIGATION_MAP.json",S["original_missing_history"])
  D.original("source11/SOURCE_ADMISSION.py",S["source_module"])
  for key,name in(("controller","SOURCE_CONTROLLER.py"),("admission_request","SOURCE_ADMISSION_REQUEST.json"),("raw_stdin","BOUND_SOURCE_STDIN.json"),("launch_contract","SOURCE_LAUNCH_CONTRACT.json")):D.original("source11/"+name,S["source_authority"][key])
  runtime=D.obj("authority/source11/request.json");exit_record=D.obj("authority/source11/exit.json")
  contract=D.obj("source11/SOURCE_LAUNCH_CONTRACT.json");completion=D.obj("source11/COMPLETION_REPORT.json")
  need(runtime["executable"]==contract["executable"]and runtime["args"]==contract["args"],"original actual SOURCE executable and argv")
  for key in("timeout_seconds","memory_max_bytes","cpu_quota_percent","cwd","default_cwd","env","nice"):need(runtime.get(key)==contract["resources"][key],"original actual SOURCE resource "+key)
  need(contract["resources"]["timeout_seconds"]==21600 and contract["resources"]["memory_max_bytes"]is None and contract["resources"]["cpu_quota_percent"]is None,"original SOURCE budget")
  need(D.raw("authority/source11/stdin.bin")==D.raw("source11/BOUND_SOURCE_STDIN.json"),"whole actual SOURCE stdin")
  need(completion["authority"]["job_id"]==runtime["job_id"]and completion["authority"]["nonce"]==runtime["launch_nonce"],"completion binds same actual source job")
  D.original("source11/SOURCE_PROOF.json",completion["source"])
  need(completion["source_authority"]==S["source_authority"]and completion["terminal_record"]["status"]=="PASS_SOURCE_ONLY","complete source authority and terminal record")
  terminal=json.loads(D.raw("authority/source11/stdout.log").decode().rstrip().splitlines()[-1]);D.original("source11/SOURCE_PROOF.json",terminal["source"])
  need(terminal==completion["terminal_record"]and exit_record["exit_code"]==0 and completion["no_SOURCE_or_native_gate_reexecuted"],"original complete SOURCE stdout and completion")
  source11=dict(status=S["status"],original=D.index["source11/SOURCE_PROOF.json"]["original"],recorded=True,rerun=False,obligations=list(obligations),all_original_obligation_records_preserved=True,actual_resources=contract["resources"],completion=D.index["source11/COMPLETION_REPORT.json"]["original"])
 for directory,values in(("source82",z),("client14",clients),("canonical14",canonical)):
  for n,b in sorted(values.items()):put(out/directory,n,b)
 put(out,"APPLICATION.json",enc(application));put(out,"CANONICAL_APPLICATION.json",enc(cap));put(out,"RECORDED_EXECUTIONS.json",enc(records))
 E=load("complex_current96_entry",ROOT/"integration/ENTRY_PREPARATION.py");entry,iv=E.derive(ROOT,application)
 for row in iv["files"]:V.whole_inverse(row)
 for n,b in entry.items():put(out/"current96-entry-candidate",n,b)
 put(out,"CURRENT96_ENTRY_WHOLE_FORWARD_INVERSE.json",enc(iv))
 need("torch"not in sys.modules,"no oracle imported")
 result=dict(status="PASS_CURRENT96_COMPLEX90_STATE_TYPED_TRUTH_PORTABLE",source_files=82,client_files=14,canonical_files=14,unit_count=64,functions=application["functions"],external_calls=application["external_calls"],source_application=pin(enc(application)),canonical_application=pin(enc(cap)),records=pin(enc(records)),parent_assembly=parent_run,source11=source11,entry=pin(enc(iv)),actual_recorded_cold=dict(compilers=64,linkers=1,native=boundary["native"]),actual_recorded_cases=dict(state=12,fresh=12,canonical_truth=149,bridge_truth=149,prior_failed_canonical=148,prior_failed_bridge=148,original_truth_clauses=15),all14_limits=application["original14_limits"],this_CLI_compiler_native_Torch_SOURCE_or_cold_executed=False,entry_actual_assembly_run=False,full_pytorch_rewrite_complete=False)
 put(out,"REPORT.json",enc(result))
 print(json.dumps({k:result[k]for k in("status","source_files","client_files","unit_count","functions","external_calls","full_pytorch_rewrite_complete")},sort_keys=True),flush=True)
if __name__=="__main__":main()
