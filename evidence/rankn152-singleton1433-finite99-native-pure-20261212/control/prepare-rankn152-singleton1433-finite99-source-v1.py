#!/usr/bin/env python3
"""Install/verify independent1433 finite99 source. No native, Torch or compiler."""
import ast,difflib,hashlib,importlib.util,json,os,stat,sys,time,traceback
from pathlib import Path
PAYLOAD=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1433-finite99-source-payload-v1.json");PIN="658ad2463e94957609f5bcb6a6f59b79998ef970ab8cc6875c2af34d0401aa6c"
WATCH={}
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def meta(s):return(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
def read(p,pin=None,size=None):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"whole ordinary source")
 b=p.read_bytes();z=p.lstat();need(meta(a)==meta(z)and len(b)==a.st_size and(pin is None or sha(b)==pin)
  and(size is None or len(b)==size),"whole stable source "+str(p))
 row=dict(bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(a.st_mode))
 need(str(p)not in WATCH or WATCH[str(p)]==row,"one immutable complete source");WATCH[str(p)]=row;return b
def js(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def write(p,b,mode=0o600):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as stream:stream.write(b)
 p.chmod(mode);need(p.read_bytes()==b,"create-only whole-byte readback")
def dump(p,x):write(p,js(x))
def body(text,name,nested=False):
 tree=ast.parse(text);nodes=[n for n in(ast.walk(tree)if nested else tree.body)if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name==name]
 need(len(nodes)==1,"unique complete body "+name);return ast.get_source_segment(text,nodes[0])
def load(p,name,pin):
 raw=read(p,pin);spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec)
 sys.modules[name]=m;exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"pure isolated source process")
 started=time.monotonic();config=json.loads(read(PAYLOAD,PIN));Q=Path(config["directory"]);O=Path(config["output"])
 need(not Q.exists()and not O.exists(),"fresh independent source and output directories");O.mkdir(parents=True)
 stage="complete-source-preflight"
 try:
  originals={key:read(row["path"],row["sha256"],row["bytes"]).decode()for key,row in config["originals"].items()}
  after={}
  for name,row in config["files"].items():
   raw=row["text"].encode();need(len(raw)==row["bytes"]and sha(raw)==row["sha256"],"full prepared file "+name)
   if name.endswith(".py"):compile(raw,name,"exec",dont_inherit=True,optimize=0)
   after[name]=row["text"]
  recovered=after["qualify.py"]
  for edit in reversed(config["qualify_edits"]):
   count=edit.get("count",1);need(recovered.count(edit["after"])==count,"complete producer inverse anchor "+edit["label"])
   recovered=recovered.replace(edit["after"],edit["before"],count)
  need(recovered==originals["qualify"],"whole producer full inverse")
  need(body(originals["qualify"],"finish_run",True)==body(after["qualify.py"],"finish_run",True),"complete original capture/exit/manifest function")
  changed={}
  for key,name in config["changed_modules"].items():
   before=originals[key];current=after[name];delta=list(difflib.ndiff(before.splitlines(keepends=True),current.splitlines(keepends=True)))
   need("".join(difflib.restore(delta,1))==before and "".join(difflib.restore(delta,2))==current,"whole module forward/reverse")
   source=config["originals"][key];changed[name]=dict(before_path=source["path"],before_bytes=len(before.encode()),before_sha256=sha(before.encode()),
    after_bytes=len(current.encode()),after_sha256=sha(current.encode()),ndiff=delta)
  identical={}
  for key,name in(("current","current_admit.py"),("replay","replay.py")):
   need(originals[key]==after[name],"complete unchanged module")
   identical[name]=dict(before_path=config["originals"][key]["path"],bytes=len(originals[key].encode()),sha256=sha(originals[key].encode()))
  preserved=[]
  names={"reader":("read_record.py",["need","sha","dump","load","execution_guard"]),
         "qualify":("qualify.py",["dump"]),
         "pure_controls":("source_controls.py",["full_record","fixture"]),
         "evidence":("evidence.py",[n.name for n in ast.parse(originals["evidence"]).body if isinstance(n,ast.FunctionDef)and n.name!="verify_native_request"])}
  for key,(name,functions)in names.items():
   for function in functions:
    need(body(originals[key],function)==body(after[name],function),"complete preserved body "+function)
    preserved.append(dict(before_path=config["originals"][key]["path"],before_sha256=sha(originals[key].encode()),
      after_name=name,after_sha256=sha(after[name].encode()),function=function))
  model=originals["model"];begin=model.index('  supplement_root=B/"rankn152-singleton-three-fixed-reference-v1"');end=model.index("  supplemental_cases=[]",begin)
  supplement=model[begin:end];need(after["selection.py"].count(supplement)==1,"complete old actual3-reference binding")
  for block in config["source_control_blocks"].values():
   need(originals["pure_controls"].count(block)==1 and after["source_controls.py"].count(block)==1,"complete original format control block")
  deriv=dict(schema="heptatorch.singleton1433.finite99-whole-module-inverse.v1",changed_modules=changed,byteidentical_files=identical,
   preserved_functions=preserved,selection_model=config["originals"]["model"],selection_module_sha256=sha(after["selection.py"].encode()),
   supplement_block=supplement,producer_declared_edits=config["qualify_edits"],
   original_capture_finish_function_sha256=sha(body(originals["qualify"],"finish_run",True).encode()),
   original_gate=config["originals"]["gate"],original_native=config["originals"]["native"],
   all_original_gate_functions_byteidentical=True,numerical_qualification_transferred=False)
  Q.mkdir(parents=True)
  for name,row in config["files"].items():write(Q/name,row["text"].encode(),row["mode"])
  for row in config["copied_files"]:
   data=read(row["path"],row["sha256"],row["bytes"]);write(Q/row["name"],data,stat.S_IMODE(Path(row["path"]).stat().st_mode))
  dump(Q/"derivation.json",deriv)
  local={}
  for path in sorted(Q.rglob("*")):
   if path.is_file():raw=read(path);local[path.relative_to(Q).as_posix()]=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(path.stat().st_mode))
  supplement_root=Path("/home/qq/heptatorch-work/20261210-96be4b2d")/"rankn152-singleton-three-fixed-reference-v1";supplement_files={}
  for path in sorted(supplement_root.rglob("*")):
   need(not path.is_symlink(),"no supplemental symlink")
   if path.is_file():
    raw=read(path);supplement_files[path.relative_to(supplement_root).as_posix()]=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(path.stat().st_mode))
  contract=dict(schema="heptatorch.singleton1433.finite99-source-contract.v1",local_inputs=local,
   candidate=dict(source_sha256="87bff1d98bd790374bebaff036945ed9f5d7b0a817dfbe80ec7eff157e12e685",
    source_contract_sha256="a2663013cdbf989192d90376e708be27364b1de411d614d7c043ff1cdefa994a",functions=1433,units=27,
    build_sha256="4d7e44d78c7a12df32cfae3df4c62a2be8aeb9878503bb3cc7e126198945ccea",
    native_sha256="d0d3186aa178d03c45b9f89425ae5dcb4cf7e2bbb9e010f5d10e1700773c2817"),
   original_producer_contract_sha256="a66fc0439ca9fbb26eaf0fe9f8ee2c39c2e4ff64d3409c475b2931f1ec486fef",
   original_pure_contract_sha256="d2b37fd48762a5f05d3af592a6b7c6b77eeb282188e955b2440475c731e975d4",
   original_gate_sha256="63911ae068ddfae1272c15b14cafdee9582ca982dd693cae8bac5cab3e8e4df0",
   original_reference_observations_sha256="519576b0560600e3a3cb604a536720b44586a1190113f579e9620c56c828f48f",
   original_selected_raw_sha256="010806e5b84c31a445242e7482c8afe9159852b0cc5047f80bc731469a9b9a66",
   supplemental_reference_observations_sha256="5423c4f58078177c9e29083945add45df4ed57b4fe637768938ce33289ab3abd",
   supplement_reference_files=supplement_files,original_reference_cases=135318,original_selected_cases=96,supplemental_cases=3,
   native_cases=99,protocol_refusals=117,late_failure_transactions=8,snapshot_fields=17,native_processes=100,
   native_timeout_seconds=1800,pure_timeout_seconds=1800,cpu_quota_percent=200,memory_max_bytes=4294967296,
   session_timeout_seconds=120,all_original_gate_functions_byteidentical=True,authority_outside_native_record=True,
   native_qualification_transferred=False,full135318_native_qualified=False,OOM_qualified=False)
  dump(Q/"source-contract.json",contract);contract_sha=sha((Q/"source-contract.json").read_bytes())
  stage="actual-current-source-cold-and-full-fixed-reference"
  admit=load(Q/"admit.py","finite1433_source_admission",local["admit.py"]["sha256"])
  profile,ledger,c=admit.admit(contract_sha);reference,recipes,selected=admit.reference_binding(c,ledger)
  need(len(selected)==99,"full finite population")
  dump(O/"source-proof.json",profile);dump(O/"reference-binding.json",reference);dump(O/"selected-reference.json",selected)
  stage="source-record-schema-and-whole-report-controls"
  controls=load(Q/"source_controls.py","finite1433_actual_source_controls",local["source_controls.py"]["sha256"])
  result=controls.check(O/"controls",contract_sha,profile,ledger,c,reference,recipes,selected)
  need(result["native_executed"]is result["Torch_executed"]is result["HIA_interpreter_used"]is False,"SOURCE only")
  admit.finish_inputs(ledger);admit.verify_local(contract_sha)
  read(Path(__file__));read(Q/"source-contract.json",contract_sha)
  for path,row in WATCH.items():admit.read(path,row["sha256"],ledger)
  admit.finish_inputs(ledger)
  dump(O/"input-inventory.json",ledger)
  source_files={}
  for path in sorted(Q.rglob("*")):
   if path.is_file():raw=read(path);source_files[path.relative_to(Q).as_posix()]=dict(path=str(path),bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(path.stat().st_mode))
  dump(O/"source-files.json",source_files)
  report=dict(schema="heptatorch.singleton1433.finite99.source-verification.v1",status="PASS_COMPLETE_FINITE99_SOURCE_REFERENCE_AND_REPLAY_CONTROLS_ONLY",
   source_directory=str(Q),source_contract_sha256=contract_sha,source_sha256=admit.SOURCE,native_sha256=admit.NATIVE,
   functions=1433,source_files=len(source_files),source_inputs=len(ledger),original_selected=96,independent_selected=3,
   original_reference_cases=135318,original_protocol_refusals_pending_native=117,original_late_transactions_pending_native=8,
   source_negative_controls=result["negative_count"],source_positive_controls=len(result["positives"]),
   native_executed=False,Torch_executed=False,HIA_interpreter_used=False,compiler_executed=False,
   numerical_qualification_transferred=False,full135318_native_qualified=False,
   source_files_sha256=sha((O/"source-files.json").read_bytes()),source_proof_sha256=sha((O/"source-proof.json").read_bytes()),
   input_inventory_sha256=sha((O/"input-inventory.json").read_bytes()),reference_binding_sha256=sha((O/"reference-binding.json").read_bytes()),
   selected_reference_sha256=sha((O/"selected-reference.json").read_bytes()),source_controls_sha256=sha((O/"controls/report.json").read_bytes()),
   seconds=time.monotonic()-started)
  dump(O/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
 except BaseException:
  dump(O/"failure.json",dict(status="FAIL_SOURCE_ONLY",stage=stage,traceback=traceback.format_exc(),
    native_executed=False,Torch_executed=False,HIA_interpreter_used=False,compiler_executed=False))
  raise
if __name__=="__main__":main()
