"""Complete contract and real raw-H corruption controls; no runtime execution."""
from pathlib import Path
import copy,json
def denied(fn,label,out):
 try:fn()
 except(AssertionError,KeyError,ValueError,TypeError,UnicodeError):out.append(label)
 else:raise AssertionError("accepted actual corrupted source/admission "+label)
def check(a,c,directory):
 directory.mkdir()
 bad=[]
 a.check_contract(c)
 for key,value in a.FIXED.items():
  changed=copy.deepcopy(c)
  changed[key]=not value if type(value)is bool else value+1 if type(value)is int else value+"changed"
  denied(lambda:a.check_contract(changed),"wrong-contract-"+key,bad)
  missing=copy.deepcopy(c);del missing[key]
  denied(lambda:a.check_contract(missing),"missing-contract-"+key,bad)
 changed=copy.deepcopy(c);changed["unexpected"]=False
 denied(lambda:a.check_contract(changed),"extra-contract-field",bad)
 for name in sorted(c["local_inputs"]):
  changed=copy.deepcopy(c);del changed["local_inputs"][name]
  denied(lambda:a.check_contract(changed),"missing-local-"+name,bad)
 original=json.loads(a.read(a.O/"actual-authority-raw-v1.json",a.FIXED["cold_authority_sha256"]))
 report=json.loads(a.read(a.O/"report.json",a.FIXED["cold_report_sha256"]))
 def inner(value):
  blocks=[x["text"]for x in value["content"]if x["type"]=="text"];a.need(len(blocks)==1,"whole tool JSON");return json.loads(blocks[0])
 def edit_block(value,key,path,replacement):
  block=inner(value[key]);target=block
  for part in path[:-1]:target=target[part]
  target[path[-1]]=replacement
  result=copy.deepcopy(value[key])
  texts=[x for x in result["content"]if x["type"]=="text"];texts[0]["text"]=json.dumps(block,sort_keys=True,indent=2)
  value[key]=result
 def evaluate(value,label,negative):
  path=directory/(label+".json");raw=a.encoded(value);a.write(path,raw)
  def run():
   request=a.authority(path,a.sha(raw),a.FIXED["cold_job"],report,("terminal","output","launch","request"))
   a.need(request==a.ACTUAL_COLD_REQUEST,"actual entire original request")
  if negative:denied(run,label,bad)
  else:run()
  return dict(path=str(path),bytes=len(raw),sha256=a.sha(raw),rejected=negative)
 fixtures=[evaluate(original,"actual-positive",False)]
 for name,path,value in(
  ("terminal-job",["job_id"],"wrong"),("terminal-state",["state"],"failed"),("terminal-exit",["exit_code"],1),
  ("terminal-confirmed",["terminal_publication_confirmed"],False),("terminal-complete",["output_complete"],False),
  ("terminal-durable",["output_durable"],False),("terminal-cancelled",["cancelled"],True),("terminal-timeout",["timed_out"],True)):
  v=copy.deepcopy(original);edit_block(v,"terminal",path,value);fixtures.append(evaluate(v,name,True))
 for name,key,path,value in(
  ("output-job","output",["job_id"],"wrong"),("launch-job","launch",["job","id"],"wrong"),
  ("launch-state","launch",["job","launch_state"],"launch_unknown"),("launch-ok","launch",["launch","ok"],False)):
  v=copy.deepcopy(original);edit_block(v,key,path,value);fixtures.append(evaluate(v,name,True))
 for stream in("stdout","stderr"):
  for field,value in(("offset",1),("next_offset",-1),("size",-1),("eof",False),("bytes_hex","00"),("text","wrong")):
   v=copy.deepcopy(original);edit_block(v,"output",[stream,field],value);fixtures.append(evaluate(v,stream+"-"+field,True))
  for field,value in(("stored",-1),("seen",-1)):
   v=copy.deepcopy(original);edit_block(v,"terminal",["log_bytes",stream,field],value);fixtures.append(evaluate(v,stream+"-"+field,True))
  for field,value in(("log_synced",False),("log_truncated",True),("log_errors","changed")):
   v=copy.deepcopy(original);edit_block(v,"terminal",[field,stream],value);fixtures.append(evaluate(v,stream+"-"+field,True))
 for field,value in(("timeout_seconds",3600),("cpu_quota_percent",100),("memory_max_bytes",1073741824),("idempotency_key","different-operation")):
  v=copy.deepcopy(original);v["request"][field]=value;fixtures.append(evaluate(v,"request-"+field,True))
 for field in("terminal","output","launch","request"):
  v=copy.deepcopy(original);del v[field];fixtures.append(evaluate(v,"missing-authority-"+field,True))
 a.need(len(fixtures)==43 and len({x["path"]for x in fixtures})==43,"one real positive and42 independent actual-authority corruptions")
 return dict(status="PASS_SOURCE_ONLY_CURRENT1433_CONTRACT_AND_ACTUAL_AUTHORITY_CONTROLS",
  contract_and_authority_refusals=bad,actual_raw_authority_fixtures=fixtures,
  native_executed=False,Torch_executed=False,compiler_executed=False)
