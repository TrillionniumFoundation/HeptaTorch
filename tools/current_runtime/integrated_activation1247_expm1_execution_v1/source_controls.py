#!/usr/bin/env python3
"""Check complete controller inverses and actual completed receipt identities; no native."""
from pathlib import Path
import argparse,ast,copy,hashlib,importlib.util,json,stat,sys,traceback
HERE=Path(__file__).resolve().parent
ADMISSION="1c71050ec8f7aaa8a8df5a3277773f98376248560222c1c6bb0801873b04d327"
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def need(ok,message):
 if not ok:raise AssertionError(message)
def main(args):
 need(sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
  and not sys.flags.optimize and __debug__ and "torch" not in sys.modules,"fixed pure isolated execution source check")
 args.output.mkdir(parents=True,exist_ok=False);seen={}
 def bind(path,pin=None):
  path=Path(path);x=path.lstat()
  need(path.resolve(strict=True)==path and stat.S_ISREG(x.st_mode) and x.st_nlink==1,"regular complete source input")
  raw=path.read_bytes();z=path.lstat();key=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns)
  need(key(x)==key(z) and len(raw)==x.st_size and (pin is None or sha(raw)==pin),"entire stable physical input")
  row=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(x.st_mode))
  need(str(path) not in seen or seen[str(path)]==row,"immutable repeated complete input");seen[str(path)]=row;return raw
 def save(name,value):
  raw=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
  with (args.output/name).open("xb") as f:f.write(raw)
 try:
  s=importlib.util.spec_from_file_location("exact1247_expm_execution_source_admission",HERE/"admission.py")
  p=importlib.util.module_from_spec(s);sys.modules[s.name]=p
  exec(compile(bind(HERE/"admission.py",ADMISSION),str(HERE/"admission.py"),"exec",dont_inherit=True,optimize=0),p.__dict__)
  contract=p.verify_framework(bind,args.expected_execution_contract_sha256)
  d=json.loads(bind(HERE/"controller-derivation.json",contract["local_inputs"]["controller-derivation.json"]))
  unchanged_functions={}
  for name,row in d["files"].items():
   new=bind(HERE/name,row["derived_sha256"]).decode();old=bind(HERE/row["origin"],row["original_sha256"]).decode()
   old_ast=ast.parse(old);new_ast=ast.parse(new)
   old_functions={x.name:ast.dump(x,include_attributes=False)for x in old_ast.body if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef))}
   new_functions={x.name:ast.dump(x,include_attributes=False)for x in new_ast.body if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef))}
   need(set(old_functions)==set(new_functions),"all original outer controller functions")
   for key in old_functions:
    if key!="main":need(old_functions[key]==new_functions[key],"entire original controller primitive "+key)
   old_main=next(x for x in old_ast.body if isinstance(x,ast.FunctionDef)and x.name=="main")
   new_main=next(x for x in new_ast.body if isinstance(x,ast.FunctionDef)and x.name=="main")
   oe=next(x for x in old_main.body if isinstance(x,ast.FunctionDef)and x.name=="execute")
   ne=next(x for x in new_main.body if isinstance(x,ast.FunctionDef)and x.name=="execute")
   need(ast.dump(oe,include_attributes=False)==ast.dump(ne,include_attributes=False),"complete original process execution and timeout body")
   old_calls=[ast.literal_eval(x.args[0])+":"+str(ast.literal_eval(x.args[2]))for x in ast.walk(old_main)
    if isinstance(x,ast.Call)and isinstance(x.func,ast.Name)and x.func.id=="execute"]
   new_calls=[ast.literal_eval(x.args[0])+":"+str(ast.literal_eval(x.args[2]))for x in ast.walk(new_main)
    if isinstance(x,ast.Call)and isinstance(x.func,ast.Name)and x.func.id=="execute"]
   need(old_calls==new_calls,"all original native/pure stage order and timeouts")
   old_guard='need(resources["available_disk_bytes"]>=16*1024**3 and resources["available_memory_bytes"]>=8*1024**3'
   need(new.count(old_guard)==old.count(old_guard)==1,"original16GiB/8GiB resource threshold")
   unchanged_functions[name]=dict(functions=sorted(k for k in old_functions if k!="main"),original_stage_budgets=old_calls)
  admitted=p.admit(bind)
  real={
   "chain":admitted["chain"],"pair":admitted["pair"],"source":admitted["source_report"],
   "fresh":json.loads(bind(p.COLD/"source-readback.json",p.PINS["fresh"])),
   "controls":json.loads(bind(p.PAIR/"source-controls.json",p.PINS["controls"]))}
  cases=[]
  def add(role,key,value):cases.append((role+":"+key,role,key,value))
  for key,value in (("status","PASS"),("source_sha256","0"*64),("project_sha256",p.BRIDGE_PROJECT),
    ("source_contract_sha256",p.BRIDGE_CONTRACT),("functions",True),("native_sha256","0"*64),
    ("build_sha256",list(reversed(p.BUILDS))),("pair_report_sha256","0"*64),
    ("source_prerequisite_job_id","1a2654939e4-10ced-9428"),("complete_original800_inverse_verified",False),
    ("all_four_same_source_exact_math_models_bound",False),("actual_math_receipt_refusals",31),
    ("inherited111_executions",2),("native_runtime_executed",True)):add("chain",key,value)
  for key,value in (("source_sha256","0"*64),("native_sha256","0"*64),("functions",1104),("units",23),
    ("native_tool_processes",50),("objects_reused",True),("original_generic_reader_modified",True),
    ("cold_directories",list(reversed(real["pair"]["cold_directories"]))),
    ("full_byte_comparisons",real["pair"]["full_byte_comparisons"][:-1])):add("pair",key,value)
  for key,value in (("project_sha256",p.MATH_PROJECT),("candidate_contract_sha256",p.MATH_CONTRACT),
    ("functions",1104),("source_sha256","0"*64),("contracts",dict(p.CONTRACTS,main="0"*64)),
    ("native_executed",True),("whole_actual_to_original800_source_chain_verified",False),
    ("complete_source_files",1703),("source_tuple_controls",10)):add("source",key,value)
  for key,value in (("original800_sha256","0"*64),("complete_source_files",1547),
    ("native_execution_performed",True),("source_proof_sha256","0"*64)):add("fresh",key,value)
  for key,value in (("corrupted_candidates",1029),("production_refusals",2059),("inherited111_executions",0),
    ("actual_math_model_receipt_refusals",31),("all_inputs_unchanged",False)):add("controls",key,value)
  refusals=[]
  for label,role,key,value in cases:
   bad=copy.deepcopy(real[role]);bad[key]=value
   try:getattr(p,"validate_"+role)(bad)
   except (AssertionError,KeyError,ValueError,TypeError) as e:refusals.append(dict(name=label,type=type(e).__name__,message=str(e)))
   else:raise AssertionError("execution identity corruption accepted: "+label)
  terminal=json.loads(bind(p.COLD/"root-actual-terminal-v1.json",p.PINS["cold_terminal"]))
  output=json.loads(bind(p.COLD/"root-actual-output-v1.json",p.PINS["cold_output"]))
  original=p.tooldata(terminal)
  for key,value in (("job_id","1a263850030-10ced-7146"),("state","failed"),("exit_code",1),
    ("output_complete",False),("output_durable",False),("terminal_publication_confirmed",False),
    ("timed_out",True),("cancelled",True)):
   bad=copy.deepcopy(original);bad[key]=value
   try:p.authority(bad,output,p.COLD_JOB,5424)
   except (AssertionError,KeyError,ValueError,TypeError) as e:refusals.append(dict(name="authority:"+key,type=type(e).__name__,message=str(e)))
   else:raise AssertionError("bad actual terminal accepted: "+key)
  need(len(refusals)==49 and len({r["name"]for r in refusals})==49,"all49 distinct meaningful receipt domain refusals")
  for path,row in list(seen.items()):
   raw=bind(Path(path),row["sha256"]);need(len(raw)==row["bytes"],"every admission input unchanged")
  save("source-inputs.json",seen)
  report=dict(status="PASS_EXACT1247_EXPM_EXECUTION_WHOLE_INVERSES_AND49_RECEIPT_REFUSALS_ONLY",
   source_sha256=p.SOURCE,functions=1247,source_contract_sha256=args.expected_execution_contract_sha256,
   cold_job_id=p.COLD_JOB,cold_chain_sha256=p.PINS["chain"],cold_pair_sha256=p.PINS["pair"],
   native_sha256=p.NATIVE,complete_source99b4_receipts_verified=True,all_original_numerical_gates_unchanged=True,
   original_whole_controller_inverses=True,original_process_primitives_and_stage_budgets=unchanged_functions,
   source_refusals=49,refusals=refusals,complete_inputs=len(seen),
   source_inputs_sha256=sha((args.output/"source-inputs.json").read_bytes()),
   native_executed=False,Torch_executed=False,compiler_executed=False,numerical_qualification_transferred=False)
  save("report.json",report)
  print(json.dumps({k:report[k]for k in ("status","source_sha256","functions","source_refusals","complete_inputs","native_executed")},sort_keys=True),flush=True)
 except BaseException:
  save("failure.json",dict(status="FAIL_EXECUTION_ADMISSION_SOURCE_ONLY",traceback=traceback.format_exc(),
   native_executed=False,Torch_executed=False,compiler_executed=False));raise
if __name__=="__main__":
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument("--output",required=True,type=Path)
 parser.add_argument("--expected-execution-contract-sha256",required=True)
 main(parser.parse_args())
