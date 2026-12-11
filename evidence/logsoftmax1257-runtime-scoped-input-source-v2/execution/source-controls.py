#!/usr/bin/env python3
"""Read actual source completion and check the fixed original runtime deadline/entry, without executing native."""
import argparse,ast,copy,hashlib,json,sys,types
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";C=B/"continuation-inputs"
Q=R/"tools/current_runtime/logsoftmax_private_nan1257_runtime_qualification_v2"
CONTROLLER=C/"run-logsoftmax1257-original462-scoped-input-native-v2.py"
CONTROLLER_SHA="9ed623a542589524290e6c6319c3d13ea0bedb7d133eed8ca7c1e53c582091a7"
S=B/"logsoftmax1257-runtime-scoped-input-source-v2";O=B/"logsoftmax1257-runtime-native-controller-controls-v2"
sha=lambda b:hashlib.sha256(b).hexdigest()
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main():
 a=argparse.ArgumentParser();a.add_argument("--source-report-sha256",required=True);a.add_argument("--source-authority-sha256",required=True)
 args=a.parse_args();assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
 raw=CONTROLLER.read_bytes();assert sha(raw)==CONTROLLER_SHA
 module=types.ModuleType("logsoftmax1257_runtime_controller_source_controls_only");module.__file__=str(CONTROLLER)
 exec(compile(raw,str(CONTROLLER),"exec",dont_inherit=True,optimize=0),module.__dict__)
 report_raw=module.read(S/"report.json",args.source_report_sha256);authority_raw=module.read(S/"actual-terminal-and-output.json",args.source_authority_sha256)
 report=module.source_admission(report_raw,authority_raw);authority=json.loads(authority_raw)
 rejected=[]
 def reject(label,action):
  try:action()
  except(ValueError,AssertionError,KeyError,TypeError):rejected.append(label);return
  raise AssertionError("actual malformed completion accepted: "+label)
 for k,v in[("source_contract_sha256","0"*64),("native_sha256","0"*64),("actual_build_sha256","0"*64),
  ("functions",1255),("scoped_input_refusals",25),("scoped_input_positives",2),
  ("original_contract_refusals",20),("original_build_refusals",20),("original_source_refusals",4),
  ("new_contract_refusals",33),("new_whole_inverse_refusals",8),("new_actual_capture_refusals",0),
  ("all47_original_refusals",False),("original_runtime_deadline_seconds",1801),
  ("original_reference_deadline_seconds",301),("source_admission_moved_outside_runtime_deadline",True),
  ("all_inputs_unchanged",False),("native_executed",True),("Torch_executed",True),
  ("compiler_executed",True),("cold_started",True),("runtime_qualification_granted",True)]:
  bad=copy.deepcopy(report);bad[k]=v;reject("actual source field "+k,lambda bad=bad:module.source_admission(enc(bad),authority_raw))
 bad=copy.deepcopy(report);bad["profiles"][1]["source_proof_sha256"]="0"*64
 reject("second actual complete source proof changed",lambda:module.source_admission(enc(bad),authority_raw))
 bad=copy.deepcopy(report);bad["profiles"].pop()
 reject("missing independently executed second source profile",lambda:module.source_admission(enc(bad),authority_raw))
 for k,v in[("state","failed"),("exit_code",1),("exit_code",False),("output_complete",False),
  ("output_durable",False),("terminal_publication_confirmed",False),("timed_out",True),
  ("cancelled",True),("job_id","unknown")]:
  bad=copy.deepcopy(authority);s=json.loads(bad["terminal"]["content"][0]["text"]);s[k]=v;bad["terminal"]["content"][0]["text"]=json.dumps(s)
  reject("terminal actual "+k+" "+repr(v),lambda bad=bad:module.source_admission(report_raw,enc(bad)))
 bad=copy.deepcopy(authority);bad["job_id"]="unknown"
 reject("unknown outer actual SOURCE job",lambda:module.source_admission(report_raw,enc(bad)))
 bad=copy.deepcopy(authority);o=json.loads(bad["output"]["content"][0]["text"]);o["stdout"]["eof"]=False;bad["output"]["content"][0]["text"]=json.dumps(o)
 reject("incomplete actual source stdout",lambda:module.source_admission(report_raw,enc(bad)))
 bad=copy.deepcopy(authority);o=json.loads(bad["output"]["content"][0]["text"]);o["stdout"]["bytes_hex"]=o["stdout"]["bytes_hex"][:-2];bad["output"]["content"][0]["text"]=json.dumps(o)
 reject("truncated actual source bytes",lambda:module.source_admission(report_raw,enc(bad)))
 bad=copy.deepcopy(authority);bad["terminal"]["isError"]=True
 reject("actual tool error is not completion",lambda:module.source_admission(report_raw,enc(bad)))
 tree=ast.parse(raw);execs=[x for x in ast.walk(tree)if isinstance(x,ast.Call)and isinstance(x.func,ast.Attribute)and x.func.attr=="execute"]
 assert len(execs)==1 and len(execs[0].args)==3 and ast.literal_eval(execs[0].args[2])==1800
 runner=module.read(Q/"run.py",module.RUN);old=module.read(Q/"origin/run.py")
 def bodies(b):
  lines=b.decode().splitlines(keepends=True)
  return{n.name:"".join(lines[n.lineno-1:n.end_lineno]).encode()for n in ast.parse(b).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 x,y=bodies(old),bodies(runner)
 assert x["profile"]==y["profile"]and x["reference"]==y["reference"]and x["Inputs"]==y["Inputs"]
 calls=[n for n in ast.walk(ast.parse(runner))if isinstance(n,ast.Call)and isinstance(n.func,ast.Attribute)and n.func.attr=="supervise"]
 assert len(calls)==1 and ast.literal_eval(calls[0].args[3])==300
 profiles=[n for n in ast.walk(ast.parse(runner))if isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id=="profile"]
 assert len(profiles)==2
 for arg in("--expected-source-report-sha256","--expected-source-authority-sha256","--expected-controller-sha256"):
  assert raw.count(repr(arg).encode())+raw.count(json.dumps(arg).encode())>=1
 assert not any(isinstance(n,ast.Call)and isinstance(n.func,ast.Attribute)and n.func.attr=="admit"for n in ast.walk(tree))
 assert module.read(S/"report.json",args.source_report_sha256)==report_raw and module.read(S/"actual-terminal-and-output.json",args.source_authority_sha256)==authority_raw
 O.mkdir(exist_ok=False)
 result=dict(status="PASS_ACTUAL_SOURCE_COMPLETION_AND_ORIGINAL_RUNTIME_ENTRY_SOURCE_CONTROLS_ONLY",
  controller_sha256=CONTROLLER_SHA,actual_source_report_sha256=sha(report_raw),actual_source_authority_sha256=sha(authority_raw),
  actual_refusals=len(rejected),controls=rejected,actual_original_source_admission_positive=True,
  complete_original_profile_and_reference_bodies_unchanged=True,original_whole_runtime_deadline_seconds=1800,
  original_reference_deadline_seconds=300,two_complete_source_profiles_inside_runtime_command=True,
  source_admission_not_precomputed_outside_runtime_command=True,only_existing_parallel_v3_pool=True,
  source_files_modified=False,Torch_executed=False,native_executed=False,new_cold_started=False)
 (O/"report.json").write_bytes(enc(result));print(json.dumps({k:result[k]for k in("status","actual_refusals","controller_sha256")}),flush=True)
if __name__=="__main__":main()
