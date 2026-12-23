"""Run original ten populations with two explicit public-backward exception-contract bindings."""
import argparse,hashlib,json,os,re,stat,sys,types
from pathlib import Path
PACKAGE=Path(__file__).resolve().parent
HERE=PACKAGE.parents[1]/"public_complex_version_joint_r43_v1"/"regression"
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
SUPERVISOR={"bytes":29904,"sha256":"6ac8543ead72b7271e0212ea3663fd27b2ee817d541e43062749219b4d300d39"}
def need(value,message):
 if not value:raise AssertionError(message)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def encoded(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def save(path,value):
 raw=value if isinstance(value,bytes)else encoded(value);path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as stream:stream.write(raw);stream.flush();os.fsync(stream.fileno())
 need(path.read_bytes()==raw,"complete output readback");return pin(raw)
def read(path,watch,expected=None):
 need(path.is_absolute()and not any(p.is_symlink()for p in(path,*path.parents)),"direct absolute input")
 first=path.lstat();need(stat.S_ISREG(first.st_mode)and first.st_nlink==1,"one regular input inode")
 with path.open("rb")as stream:
  opened=os.fstat(stream.fileno());raw=stream.read();last=os.fstat(stream.fileno())
 physical={k:str(getattr(last,k))for k in FIELDS}
 need(physical=={k:str(getattr(first,k))for k in FIELDS}=={k:str(getattr(opened,k))for k in FIELDS}=={k:str(getattr(path.lstat(),k))for k in FIELDS},"stable complete file")
 if expected is not None:need(pin(raw)=={k:expected[k]for k in("bytes","sha256")},"complete pinned input: "+str(path))
 item={**pin(raw),"physical":physical};need(str(path)not in watch or watch[str(path)]==item,"all input bytes and physical identity unchanged");watch[str(path)]=item;return raw
def main():
 p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 for key in("client","client-index","binary","output"):p.add_argument("--"+key,type=Path,required=True)
 p.add_argument("--expected-image-sha256",required=True);a=p.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"unoptimized -I -S -B")
 watch={};own_raw=read(Path(__file__).resolve(),watch)
 transition_raw=read(PACKAGE/"BINDING.json",watch);transition=json.loads(transition_raw)
 original_runner=read(HERE/"run_r2.py",watch,transition["runner_before"])
 recovered=own_raw
 for change in reversed(transition["runner_edits"]):
  before=change["before"].encode();after=change["after"].encode();need(recovered.count(after)==1,"one exact public transition runner inverse");recovered=recovered.replace(after,before,1)
 need(recovered==original_runner,"whole original public runner inverse");own_raw=recovered
 binding=json.loads(read(HERE/"ENV_EXEC_BINDING.json",watch));basis=read(HERE/"run.py",watch,binding["basis"])
 recovered=own_raw
 for change in reversed(binding["changes"]):
  before=change["before"].encode();after=change["after"].encode();need(recovered.count(after)==1,"one exact environment binding inverse");recovered=recovered.replace(after,before,1)
 need(recovered==basis,"complete preceding runner inverse")
 env_exec=read(HERE/"exec_env.py",watch,binding["exec_env"])
 idx=json.loads(read(HERE/"FROZEN_INPUTS.json",watch))
 phases_raw=read(HERE/"ORIGINAL_PHASES.json",watch,idx["original_phases"]);old_phases=json.loads(phases_raw)
 need(len(old_phases)==10 and all(x["status"]=="PASS"for x in old_phases),"complete fixed original ten-phase plan")
 client_index_raw=read(a.client_index,watch);modules=json.loads(client_index_raw)
 need(len(modules)==14 and {x.name for x in(a.client/"heptatorch").iterdir()}==set(modules),"complete exact fourteen-module client")
 clients={name:read(a.client/"heptatorch"/name,watch,expected)for name,expected in modules.items()}
 binary_raw=read(a.binary,watch);image=pin(binary_raw);need(image["sha256"]==a.expected_image_sha256 and os.access(a.binary,os.X_OK),"exact executable image")
 sources={name:read(HERE/"frozen"/name,watch,expected)for name,expected in idx["files"].items()}
 for name,item in transition["tests"].items():
  before=read(PACKAGE/"before"/name,watch,item["before"]);after=read(PACKAGE/"after"/name,watch,item["after"])
  need(sources[name]==before,"whole original test input")
  candidate=before
  for change in item["edits"]:
   old,new=change["before"].encode(),change["after"].encode();need(candidate.count(old)==1,"one test boundary binding");candidate=candidate.replace(old,new,1)
  need(candidate==after,"whole test forward binding")
  for change in reversed(item["edits"]):
   old,new=change["before"].encode(),change["after"].encode();need(candidate.count(new)==1,"one inverse test boundary binding");candidate=candidate.replace(new,old,1)
  need(candidate==before,"whole original test inverse");sources[name]=after
 raw=read(HERE/"process_supervisor.py",watch,SUPERVISOR)
 sup=types.ModuleType("public_api_regression_supervisor");sup.__file__=str(HERE/"process_supervisor.py");exec(compile(raw,sup.__file__,"exec"),sup.__dict__)
 out=a.output;need(out.is_absolute()and not out.exists(),"fresh absolute output");out.mkdir(mode=0o700)
 tree=out/"control-tree"
 for name,b in sources.items():save(tree/name,b)
 for name,b in clients.items():save(tree/"bindings/python/heptatorch"/name,b)
 for name,b in sources.items():need((tree/name).read_bytes()==b,"whole staged public test/controller bytes")
 need({x.name:pin(x.read_bytes())for x in(tree/"bindings/python/heptatorch").iterdir()}==modules,"all staged target client module pins")
 save(out/"inputs-before.json",watch)
 old_root=idx["original_output"];new_root=str(out)
 old_binary=idx["original_binary"];old_sha=idx["original_image_sha256"]
 need(all(x["request"]["cwd"]==old_root+"/control-tree"for x in old_phases),"exact original execution tree")
 def rebind(text):
  return text.replace(old_root,new_root).replace(old_binary,str(a.binary)).replace(old_sha,a.expected_image_sha256)
 def inverse(text):
  return text.replace(new_root,old_root).replace(str(a.binary),old_binary).replace(a.expected_image_sha256,old_sha)
 rows=[];errors=[];os.chdir(tree)
 for phase in old_phases:
  name=phase["name"];original=phase["request"]
  request={"argv":[rebind(x)for x in original["argv"]],"cwd":rebind(original["cwd"]),"explicit_environment":{k:rebind(v)for k,v in original["explicit_environment"].items()},"timeout_seconds":original["timeout_seconds"]}
  recovered={"argv":[inverse(x)for x in request["argv"]],"cwd":inverse(request["cwd"]),"explicit_environment":{k:inverse(v)for k,v in request["explicit_environment"].items()},"timeout_seconds":request["timeout_seconds"]}
  need(recovered==original,"whole original phase request inverse")
  directory=out/"observations"/name;directory.mkdir(parents=True)
  save(directory/"request.json",request);save(directory/"request-inverse.json",{"original":original,"executed":request,"whole_original_request_inverse":True,"test_controller_observer_and_expected_bytes_unchanged":name not in ("mode34","live32"),"public_error_type_contract_transition":name in ("mode34","live32"),"all_original_numeric_inputs_and_comparisons_unchanged":True})
  request_pin=pin((directory/"request.json").read_bytes())
  dispatch=[sys.executable,"-I","-S","-B",str(HERE/"exec_env.py"),"--request",str(directory/"request.json"),"--request-sha256",request_pin["sha256"],"--receipt",str(directory/"environment-exec.json")]
  save(directory/"dispatch.json",{"argv":dispatch,"original_request":request,"exec_env":pin(env_exec),"same_owned_pid_exec":True})
  with(directory/"stdout").open("xb")as stdout,(directory/"stderr").open("xb")as stderr:
   receipt=sup.supervise(dispatch,stdout,stderr,request["timeout_seconds"])
  save(directory/"supervision.json",receipt)
  stdout_raw=(directory/"stdout").read_bytes();stderr_raw=(directory/"stderr").read_bytes()
  result={"name":name,"expected":phase["expected"],"status":"FAIL","exit_code":receipt.get("exit_code"),"entry_streams_closed":stdout.closed and stderr.closed,"stdout":pin(stdout_raw),"stderr":pin(stderr_raw)}
  try:
   need(not receipt["timed_out"] and receipt["exit_code"]==0 and all(receipt.get(k)is True for k in("cleanup_complete","all_owned_children_reaped","supervisor_reaped","all_child_stream_descriptors_closed","receipt_pipe_eof")),"original phase exited successfully and all descendants reaped")
   environment_receipt=json.loads((directory/"environment-exec.json").read_bytes())
   need(environment_receipt["argv"]==request["argv"] and environment_receipt["cwd"]==request["cwd"] and environment_receipt["explicit_environment"]==request["explicit_environment"] and environment_receipt["request"]==request_pin,"all original argv/cwd/explicit environment restored before exec")
   result["original_explicit_environment_verified"]=True
   if phase["observed"]is None:
    text=stderr_raw.decode();need(re.search(r"Ran "+str(phase["expected"])+r" tests? in ",text)is not None and text.rstrip().endswith("OK"),"complete original unittest population passed")
   else:
    lines=[x for x in stdout_raw.decode().splitlines()if x.strip()]
    need(bool(lines),"original program terminal summary")
    observed=json.loads(lines[-1]);result["original_program_terminal_summary"]=observed
    for key,expected in phase["observed"].items():
     if expected is not None:need(observed.get(key)==expected,"exact original terminal summary field: "+key)
   result["status"]="PASS"
  except BaseException as error:
   result["error"]={"type":type(error).__name__,"message":str(error)};errors.append(result)
  save(directory/"result.json",result);rows.append(result);print(json.dumps(result,sort_keys=True),flush=True)
 for name,b in sources.items():need((tree/name).read_bytes()==b,"staged explicit public contract test bytes unchanged")
 need({x.name:pin(x.read_bytes())for x in(tree/"bindings/python/heptatorch").iterdir()}==modules,"staged complete client unchanged")
 for path in list(watch):read(Path(path),watch)
 save(out/"inputs-after.json",watch)
 report={"schema":1,"status":"PASS"if not errors else"FAILURES_PRESERVED","phases":rows,"passed_phases":sum(x["status"]=="PASS"for x in rows),"complete_original_phases":10,"client":modules,"client_index":pin(client_index_raw),"image":image,"all_inputs_unchanged":True,"inputs":pin((out/"inputs-after.json").read_bytes()),"all_original_test_controller_observer_expected_bytes_unchanged":False,"all_original_numeric_inputs_and_comparisons_unchanged":True,"two_public_error_type_contracts_explicitly_versioned":True,"public_error_contract_binding":pin(transition_raw),"all_original_requests_inverse":True,"full_pytorch_rewrite_complete":False}
 rp=save(out/"report.json",report);print(json.dumps({"status":report["status"],"passed_phases":report["passed_phases"],"report":rp},sort_keys=True),flush=True)
 raise SystemExit(0 if not errors else 2)
if __name__=="__main__":main()
