#!/usr/bin/env python3
"""Install exact1433 role7 successor and run complete SOURCE controls only."""
from pathlib import Path
import ast,hashlib,importlib.util,json,os,stat,sys,time,traceback
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime";C=B/"continuation-inputs"
PAYLOAD=C/"rankn152-singleton1433-original-role7-source-payload-v1.json";PAYLOAD_SHA="437cf2047ad13dbf090f41563e5bf418d50aabc57b13ea0b72040bea8327fdcb"
O=B/"rankn152-singleton1433-original-role7-source-v1"
WATCH={}
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def encode(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def meta(s):return(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
def read(path,pin=None):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode)and not path.is_symlink()and a.st_nlink==1,"whole single-link regular input")
 raw=path.read_bytes();need(meta(a)==meta(path.lstat())and len(raw)==a.st_size and(pin is None or sha(raw)==pin),"whole unchanged bytes "+str(path))
 item=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(a.st_mode));need(str(path)not in WATCH or WATCH[str(path)]==item,"one whole input identity");WATCH[str(path)]=item;return raw
def write(path,raw):
 with path.open("xb")as f:f.write(raw)
def load(path,pin,name):
 raw=read(path,pin);m=importlib.util.module_from_spec(importlib.util.spec_from_file_location(name,path));sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def audit(event,args):
 if event in("subprocess.Popen","os.system","os.posix_spawn","os.posix_spawnp","os.fork","os.forkpty","resource.prlimit","resource.setrlimit"):raise AssertionError("SOURCE cannot execute child or pressure")
 if event=="import"and args and(args[0]=="torch"or args[0].startswith("torch.")):raise AssertionError("SOURCE cannot import Torch")
sys.addaudithook(audit)
need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and "torch"not in sys.modules,"isolated pure SOURCE")
O.mkdir();stage="all-original22-before-and-after";started=time.monotonic()
try:
 data=json.loads(read(PAYLOAD,PAYLOAD_SHA));Q=Path(data["directory"]);oldQ=Path(data["parent_directory"])
 need(data["schema"]=="heptatorch.singleton1433.role7-source-payload.v1"and not Q.exists(),"new explicit source directory")
 need(len(data["original22"])==22 and {p.relative_to(oldQ).as_posix()for p in oldQ.rglob("*")if p.is_file()}==set(data["original22"]),"whole frozen original22 directory")
 old={}
 for name,row in data["original22"].items():
  raw=read(oldQ/name,row["sha256"]);need(len(raw)==row["bytes"],"original complete input size");old[name]=raw
 new=dict(old);changed={}
 for f in data["modified_files"]:
  raw=f["text"].encode();name=Path(f["path"]).name
  need(Path(f["path"]).parent==Q and len(raw)==f["bytes"]and sha(raw)==f["sha256"]and name not in changed,"all new source text exact")
  changed[name]=raw;new[name]=raw
 need(len(changed)==8 and len(data["whole_module_derivations"])==7,"seven entire original modules and one new source-only control")
 for d in data["whole_module_derivations"]:
  work=old[d["name"]]
  need(sha(work)==d["original"]["sha256"],"whole original module SHA")
  for e in d["edits"]:
   a,b=e["before"].encode(),e["after"].encode();need(work.count(a)==e["count"],"complete forward boundary");work=work.replace(a,b,e["count"])
  need(work==new[d["name"]]and sha(work)==d["after_sha256"],"whole forward equality")
  for e in reversed(d["edits"]):
   a,b=e["before"].encode(),e["after"].encode();need(work.count(b)==e["count"],"complete inverse boundary");work=work.replace(b,a,e["count"])
  need(work==old[d["name"]],"whole inverse equality")
 changed_names={x["name"]for x in data["whole_module_derivations"]}
 unchanged=sorted(set(old)-changed_names-{"binding-derivation.json","source-contract.json"})
 deriv=dict(schema="heptatorch.singleton1433.original-role7.whole22-derivation.v1",parent_directory=str(oldQ),
  source_sha256=data["source_sha256"],native_sha256=data["native_sha256"],
  original22={name:dict(bytes=len(raw),sha256=sha(raw),text=raw.decode())for name,raw in old.items()},
  whole_module_derivations=data["whole_module_derivations"],unchanged=unchanged,
  corrected_reader_ancestor=data["corrected_reader_ancestor"],native_roles_selected=[7],original_plan_roles=12,
  original1411_native_and_pure_results_retained=True,qualification_transferred=False,
  unchanged_budgets=dict(read_seconds=120,native_seconds=1800,pure_seconds=1800,CPU_percent=200,memory_bytes=4294967296,maximum_output_bytes=134217728,Owner_bytes=536870912,wire_bytes=1048576,margin_bytes=65536,attempts=128))
 new["binding-derivation.json"]=encode(deriv)
 c=json.loads(old["source-contract.json"]);c.update(data["contract_updates"]);c["local_inputs"]={name:sha(raw)for name,raw in sorted(new.items())if name!="source-contract.json"}
 new["source-contract.json"]=encode(c)
 need(len(new)==23 and len(c["local_inputs"])==22,"all current23 sources and original22 inverse")
 for name,raw in new.items():
  if name.endswith(".py"):compile(raw,str(Q/name),"exec",dont_inherit=True,optimize=0)
  else:json.loads(raw)
 Q.mkdir()
 for name,raw in sorted(new.items()):write(Q/name,raw);os.chmod(Q/name,0o644);read(Q/name,sha(raw))
 source_manifest={name:dict(path=str(Q/name),bytes=len(raw),sha256=sha(raw),mode=420)for name,raw in sorted(new.items())}
 write(O/"source-files.json",encode(source_manifest))
 contract_sha=sha(new["source-contract.json"])
 stage="actual-current1433-source-cold-and-whole-allocator-binding"
 s=load(Q/"support.py",c["local_inputs"]["support.py"],"own1433_role7_source_support")
 accepted,rows,proof=s.admit(contract_sha,read);need(accepted==c,"same entire source contract")
 write(O/"source-proof.json",encode(proof))
 stage="all-original16-reference-and12-report-construction-controls"
 state=s.helpers(read);gate=s.load(Q/"gate.py","own1433_unchanged_actual_role7_gate",c["local_inputs"]["gate.py"],read)
 controls=s.load(Q/"source_controls.py","own1433_role7_original_controls",c["local_inputs"]["source_controls.py"],read)
 selected=s.load(Q/"selected_scope.py","own1433_original_selected_role7",c["local_inputs"]["selected_scope.py"],read)
 pagination=s.load(Q/"pagination_controls.py","own1433_original_pagination26",c["local_inputs"]["pagination_controls.py"],read)
 original_controls=dict(original12=controls.check(s,c,gate,rows,state),selected_role7=selected.check_source(s,gate,rows,state),actual_pagination26=pagination.check(s,c,read))
 write(O/"source-controls.json",encode(original_controls))
 stage="original-real25-frame-transport26-source-controls-and-correct-current-reader"
 reader_controls=s.load(Q/"reader_controls.py","own1433_current_reader_controls",c["local_inputs"]["reader_controls.py"],read)
 rr=reader_controls.check(O/"original1411-transport-source-controls",s,c)
 write(O/"reader-controls.json",encode(rr))
 stage="complete-unchanged-input-census"
 for path,raw in state["q"].witness.source_inventory([s,gate,controls,selected,pagination,reader_controls,*state["ctx"]["modules"],*list(sys.modules.values())]).items():
  need(read(path,sha(raw))==raw,"entire actually imported source")
 for path,row in list(WATCH.items()):need(len(read(path,row["sha256"]))==row["bytes"],"every bound input unchanged")
 write(O/"input-inventory.json",encode(WATCH))
 report=dict(status="PASS_SINGLETON1433_ORIGINAL_ROLE7_ALL_SOURCE_ALLOCATOR_REFERENCE_AND_READER_CONTROLS_ONLY",
  source_sha256=data["source_sha256"],native_sha256=data["native_sha256"],build_sha256=data["build_sha256"],functions=1433,
  source_files=23,source_contract_sha256=contract_sha,producer_sha256=c["local_inputs"]["qualify.py"],reader_sha256=c["local_inputs"]["read_record.py"],
  whole_original22_inputs=True,whole_module_inverses=len(data["whole_module_derivations"]),whole_corrected_physical_reader_inverse=True,
  original_gate_sha256=c["local_inputs"]["gate.py"],selected_scope_sha256=c["local_inputs"]["selected_scope.py"],
  original_reference_cases=16,selected_original_role=7,native_cases_planned=1,maximum_output_bytes=134217728,
  read_seconds=120,native_seconds=1800,pure_seconds=1800,CPU_percent=200,memory_bytes=4294967296,Owner_bytes=536870912,wire_bytes=1048576,margin_bytes=65536,attempts=128,
  source_proof_sha256=sha((O/"source-proof.json").read_bytes()),source_manifest_sha256=sha((O/"source-files.json").read_bytes()),
  source_controls_file_sha256=c["local_inputs"]["source_controls.py"],source_controls_report_sha256=sha((O/"source-controls.json").read_bytes()),
  reader_controls_sha256=sha((O/"reader-controls.json").read_bytes()),original_actual_H_pagination_refusals=26,original_actual_transport_refusals=26,
  source_inputs=len(WATCH),input_inventory_sha256=sha((O/"input-inventory.json").read_bytes()),
  Torch_executed=False,native_executed=False,OS_pressure_applied=False,qualification_transferred=False,seconds=time.monotonic()-started)
 write(O/"report.json",encode(report));print(json.dumps(report,sort_keys=True),flush=True)
except BaseException:
 write(O/"failure.json",encode(dict(status="FAIL_SOURCE_ONLY",stage=stage,traceback=traceback.format_exc(),native_executed=False,Torch_executed=False)));raise
