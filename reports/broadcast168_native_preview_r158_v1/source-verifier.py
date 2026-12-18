#!/usr/bin/env python3
"""Admit the complete broadcast observer preview without importing any runtime observer."""
import ast,hashlib,importlib.util,json,stat,sys,time,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PREVIEW=dict(bytes=1574341,sha256="9735baeb98cfc36d330ac1154c4062b948c1ee2e9e647cfe3ca33075b4455be5")
PARENT=dict(bytes=1051017,sha256="a065a29a4b429fbd6b3c483b3c39754f52c15c5824342528e0be3b5aaf0f0207")
REFERENCE=dict(bytes=1962365,sha256="54e5eb4a897c4ff1601326bc7bb6543f46fefcef6026beedfde0bfb9a656a39b")
BOUND={};AUDIT=dict(process_attempts=0,network_attempts=0)
def need(ok,m):
 if not ok:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p,want=None):
 a=p.lstat();need(p.resolve()==p and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"ordinary entire input");b=p.read_bytes();z=p.lstat()
 need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns")),"whole stable source input")
 q=pin(b);need(want is None or q==want,"whole input identity");need(str(p) not in BOUND or BOUND[str(p)]==q,"unchanged entire input");BOUND[str(p)]=q;return b
def roundtrip(before,after,row,label):
 need(pin(before)==row["original"] and pin(after)==row["effective"],"whole endpoints "+label)
 current=before.decode()
 for e in row["edits"]:
  need(current.count(e["before"])==e["count"],"whole forward count "+label);current=current.replace(e["before"],e["after"])
 need(current.encode()==after,"entire forward "+label)
 current=after.decode()
 for e in reversed(row["edits"]):
  need(current.count(e["after"])==e["count"],"whole inverse count "+label);current=current.replace(e["after"],e["before"])
 need(current.encode()==before,"entire inverse "+label)
 return dict(original=pin(before),effective=pin(after),edits=len(row["edits"]),whole_forward=True,whole_inverse=True)
def audit(event,args):
 if event in ("subprocess.Popen","os.system","os.posix_spawn","os.posix_spawnp"):
  AUDIT["process_attempts"]+=1;raise RuntimeError("preview source check forbids child execution")
 if event.startswith("socket."):
  AUDIT["network_attempts"]+=1;raise RuntimeError("preview source check forbids network")
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated source-only preview")
 out=ROOT/"preview-source-actual-v1";out.mkdir(exist_ok=False);start=time.monotonic()
 result=dict(schema="heptatorch.broadcast168.complete-native-preview-source-check.r158.v1",status="FAIL",runtime_config_bound=False,current_reference_bound=False,native_executed=False,Torch_executed=False,observer_executed=False)
 try:
  payload=read(ROOT/"native-preview.json",PREVIEW);p=json.loads(payload)
  parent=json.loads(read(ROOT/"basis-singlemul77-packet.json",PARENT))
  reference=json.loads(read(Path("/dev/shm/heptatorch-audit-broadcast168-reference-r158-v1/capsule-v1/package.json"),REFERENCE))
  files={k:r["text"].encode() for k,r in p["files"].items()}
  need(len(files)==88 and set(files)==set(p["source_index"]["files"]),"entire88-source preview census")
  asts={}
  for name,raw in files.items():
   row=p["files"][name];n=Path(name)
   need(not n.is_absolute() and ".." not in n.parts and pin(raw)==dict(bytes=row["bytes"],sha256=row["sha256"])==p["source_index"]["files"][name],"whole frozen preview member")
   if name.endswith(".py"):tree=ast.parse(raw,filename=name);asts[name]=len(list(ast.walk(tree)))
  immediate=json.loads(files["probe/whole-immediate-inverses.json"]);historical=json.loads(files["probe/whole-source-inverses.json"])
  need(set(immediate["files"])==set(historical["files"])=={"engine.py","binding.py","cold-reader.py","source-bridge.py","cases.py","reader.py","preflight.py","run.py","gate_stage.py"},"all nine complete original observer chains")
  inverse_results={"immediate":{},"historical":{}}
  for name,row in immediate["files"].items():
   before=files["probe/"+row["basis"]];after=files["probe/"+name]
   need(before==parent["files"]["probe/"+name]["text"].encode(),"entire actual77 source basis")
   inverse_results["immediate"][name]=roundtrip(before,after,row,"immediate:"+name)
  for name,row in historical["files"].items():
   inverse_results["historical"][name]=roundtrip(files["probe/"+row["basis"]],files["probe/"+name],row,"historical:"+name)
  corrected=json.loads(files["probe/corrected-singlelinear160-engine-inverse.json"])
  roundtrip(files["probe/basis-singlemul-engine.py"],files["probe/basis-corrected-singlelinear160-engine.py"],corrected,"successful corrected160 engine")
  e=historical["files"]["engine.py"]["edits"];need(len(e)==13,"eight original,three lifetime,and two domain edits")
  bridge=json.loads(files["probe/broadcast-source-bridge-parent-inverse.json"])
  roundtrip(files["probe/basis-singlemul-source-bridge.py"],files["probe/source-bridge.py"],bridge,"full source bridge")
  for name in ("model.py","model-derivation.json","derive.py","original277-source-pins.json"):
   need(files["probe/"+name]==parent["files"]["probe/"+name]["text"].encode(),"unchanged whole original observer "+name)
  need(len(json.loads(files["probe/original277-source-pins.json"]))==277,"full original helper census")
  for name in ("cases.py","cases.json","population-origin.json"):
   need(files["probe/"+name]==reference["files"][name]["text"].encode(),"entire reference literal input/action "+name)
  basis=reference["files"]["run.py"]["text"];fp=json.loads(files["probe/fixed215-validation-derivation.json"])
  need(files["probe/basis-fixed215-broadcast168-run.py"]==basis.encode() and pin(basis.encode())==fp["whole_original"],"whole fixed reference coordinator basis")
  begin=basis.index(fp["start_marker"]);end=basis.index(fp["end_marker"],begin)
  validation="\n".join(line[8:] if line.startswith(" "*8) else line for line in basis[begin:end].split("\n"))+"\n"
  need(validation.encode()==files["probe/fixed215-validation-block.py"] and pin(validation.encode())==fp["block"] and fp["complete_original_validation_block_unchanged"],"all original current215 verification statements")
  sys.addaudithook(audit)
  materialized=out/"preview"
  for name,raw in files.items():
   path=materialized/name;path.parent.mkdir(parents=True,exist_ok=True)
   with path.open("xb") as f:f.write(raw)
   path.chmod(0o644);need(read(path)==raw,"whole materialized source member")
  spec=importlib.util.spec_from_file_location("broadcast168_frozen_literal_inputs",materialized/"probe/cases.py")
  cases=importlib.util.module_from_spec(spec);spec.loader.exec_module(cases);rows=cases.cases()
  counts=dict(cases=len(rows),events=sum(len(r["actions"]) for r in rows),backwards=sum(a.startswith("backward_") for r in rows for a in r["actions"]),errors=sum(r["error_events"] for r in rows),mutations=sum(a.startswith("mutate_") for r in rows for a in r["actions"]),releases=sum(a.startswith("release_") for r in rows for a in r["actions"]))
  need(counts==p["population"]==dict(cases=168,events=480,backwards=444,errors=15,mutations=24,releases=12),"complete168 frozen action/geometry census")
  need([sum(r["operation"]==op for r in rows) for op in ("add","sub","mul","div")]==[42]*4 and [sum(r["requires_grad"]==flags for r in rows) for flags in ([True,False],[False,True],[True,True])]==[56]*3,"full four-operation by three-flag domain")
  need("torch" not in sys.modules and not any(name in sys.modules for name in ("binding","engine","model","reader")),"no candidate observer or runtime import")
  need(AUDIT==dict(process_attempts=0,network_attempts=0),"source-only execution")
  for path,want in list(BOUND.items()):need(pin(read(Path(path)))==want,"all complete inputs reread")
  result.update(status="PASS_COMPLETE88_PREVIEW_SOURCES_AND_ALL18_WHOLE_OBSERVER_CHAINS",preview=PREVIEW,parent=PARENT,reference_source=REFERENCE,files=len(files),python_ASTs=asts,whole_inverses=inverse_results,counts=counts,whole_original277_census_retained=True,physical_original277_reread_here=False,original_model_byte_identical=True,complete_corrected160_engine_inverse=True,all_inputs_unchanged=True,inputs=BOUND,audit=AUDIT)
 except BaseException:
  result["error"]=traceback.format_exc();raise
 finally:
  result["elapsed_seconds"]=time.monotonic()-start
  with (out/"report.json").open("x") as f:f.write(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n")
 print(json.dumps({k:result[k] for k in ("status","files","counts","elapsed_seconds")}),flush=True)
if __name__=="__main__":main()
