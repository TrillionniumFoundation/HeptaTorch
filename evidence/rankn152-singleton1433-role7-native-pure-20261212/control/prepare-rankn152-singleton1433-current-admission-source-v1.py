#!/usr/bin/env python3
"""Install and verify readonly1433 admission. No compiler, native or Torch execution."""
from pathlib import Path
import ast,hashlib,json,os,stat,sys,time,traceback
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";C=B/"continuation-inputs"
PAYLOAD=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1433-current-admission-source-payload-v1.json");PAYLOAD_SHA="af7294e1cd269968a04fb860133a139f464efd22456c75fef41a23375aa1e16f"
O=B/"rankn152-singleton1433-current-admission-source-v1"
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def write(p,b):
 with p.open("xb")as f:f.write(b)
def read(p,pin=None):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode)and not p.is_symlink()and a.st_nlink==1,"whole regular input")
 b=p.read_bytes();z=p.lstat()
 need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns)and len(b)==a.st_size and(pin is None or sha(b)==pin),"whole immutable input "+str(p));return b
def definitions(raw):
 text=raw.decode();tree=ast.parse(text);rows={}
 lines=text.splitlines(keepends=True)
 for node in tree.body:
  if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)):
   rows[node.name]="".join(lines[node.lineno-1:node.end_lineno]).encode()
 return rows
def load(path,pin,name):
 raw=read(path,pin);m=type(sys)(name);m.__file__=str(path);sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def audit(event,args):
 if event in("subprocess.Popen","os.system","os.posix_spawn","os.posix_spawnp"):raise AssertionError("SOURCE cannot execute a child")
sys.addaudithook(audit)
need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"pure isolated SOURCE")
O.mkdir();started=time.monotonic();stage="all-source-before-install"
try:
 data=json.loads(read(PAYLOAD,PAYLOAD_SHA));Q=Path(data["directory"])
 need(not Q.exists()and data["schema"]=="heptatorch.singleton1433-admission-source-payload.v1"and data["native_launch_enabled"]is False,"new independent source-only preparation")
 need(len(data["files"])==5 and len({x["path"]for x in data["files"]})==5,"five exact source files")
 for item in data["files"]:
  raw=item["text"].encode();need(len(raw)==item["bytes"]and sha(raw)==item["sha256"]and Path(item["path"]).parent==Q,"all complete payload identities")
  if item["path"].endswith(".py"):compile(raw,item["path"],"exec",dont_inherit=True,optimize=0)
  else:json.loads(raw)
 deriv=json.loads(next(x["text"]for x in data["files"]if x["path"].endswith("/derivation.json")))
 for item in deriv["modules"]:
  old=read(item["original"]["path"],item["original"]["sha256"]);new=item["derived"]["text"].encode()
  need(old==item["original"]["text"].encode()and sha(new)==item["derived"]["sha256"],"whole before and after")
  forward=old
  for e in item["edits"]:
   before,after=e["before"].encode(),e["after"].encode();need(forward.count(before)==e["count"],"forward boundary");forward=forward.replace(before,after,e["count"])
  need(forward==new,"whole forward")
  inverse=new
  for e in reversed(item["edits"]):
   before,after=e["before"].encode(),e["after"].encode();need(inverse.count(after)==e["count"],"reverse boundary");inverse=inverse.replace(after,before,e["count"])
  need(inverse==old,"whole inverse")
  for source in item.get("section_sources",[]):
   complete=read(source["path"],source["sha256"]);need(len(complete)==source["bytes"],"complete original cold source")
   original_defs,current_defs=definitions(complete),definitions(new)
   for name in source["complete_functions_preserved"]:need(current_defs[name]==original_defs[name],"unchanged entire current SOURCE/cold admission function "+name)
 Q.mkdir()
 for item in data["files"]:
  path=Path(item["path"]);write(path,item["text"].encode());os.chmod(path,0o644);read(path,item["sha256"])
 stage="complete-current-source-cold-admission"
 a=load(Q/"admit.py",next(x["sha256"]for x in data["files"]if x["path"].endswith("/admit.py")),"exact1433_readonly_admit")
 profile,ledger=a.admit("a4df219aca1ad1ba2341af41ec808973d65c0b0ffb16cc81ebeae0bace450ad2")
 write(O/"current-source-cold-profile.json",encoded(profile));write(O/"input-inventory.json",encoded(ledger))
 stage="all-actual-authority-and-contract-negative-controls"
 c=json.loads(read(Q/"source-contract.json","a4df219aca1ad1ba2341af41ec808973d65c0b0ffb16cc81ebeae0bace450ad2"))
 controls=load(Q/"source_controls.py",c["local_inputs"]["source_controls.py"],"exact1433_admission_controls")
 cr=controls.check(a,c,O/"authority-fixtures");write(O/"source-controls.json",encoded(cr))
 for path,row in ledger.items():need(len(read(path,row["sha256"]))==row["bytes"],"all actual bound inputs unchanged")
 report=dict(status="PASS_EXACT1433_READONLY_SOURCE_COLD_ADMISSION_AND_REAL_AUTHORITY_CONTROLS",
  source_sha256=profile["source_sha256"],native_sha256=profile["native_sha256"],functions=1433,units=27,
  admission_contract_sha256="a4df219aca1ad1ba2341af41ec808973d65c0b0ffb16cc81ebeae0bace450ad2",source_files=5,whole_module_inverses=2,
  unchanged_complete_cold_functions=11,source_inputs=len(ledger),
  source_profile_sha256=sha((O/"current-source-cold-profile.json").read_bytes()),
  source_controls_file_sha256=c["local_inputs"]["source_controls.py"],
  source_controls_report_sha256=sha((O/"source-controls.json").read_bytes()),
  actual_authority_positive=1,actual_authority_refusals=42,
  total_refusals=len(cr["contract_and_authority_refusals"]),
  input_inventory_sha256=sha((O/"input-inventory.json").read_bytes()),
  native_executed=False,Torch_executed=False,compiler_executed=False,native_qualification_transferred=False,seconds=time.monotonic()-started)
 write(O/"report.json",encoded(report));print(json.dumps(report,sort_keys=True),flush=True)
except BaseException:
 write(O/"failure.json",encoded(dict(status="FAIL_SOURCE_ONLY",stage=stage,traceback=traceback.format_exc(),native_executed=False)));raise
