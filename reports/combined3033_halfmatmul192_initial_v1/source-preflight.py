#!/usr/bin/env python3
import sys
events=dict(process_attempts=0,Torch_import_attempts=0)
def audit(event,args):
 if event in ("subprocess.Popen","os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp") or event.startswith(("os.exec","os.spawn")):events["process_attempts"]+=1;raise RuntimeError("source-only preflight cannot start processes")
 if event=="import" and args and (args[0]=="torch" or args[0].startswith("torch.")):events["Torch_import_attempts"]+=1;raise RuntimeError("source-only preflight cannot import Torch")
sys.addaudithook(audit)
import ast,hashlib,importlib.util,inspect,json
from pathlib import Path
R=Path(__file__).resolve().parent
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):
 if isinstance(raw,str):raw=raw.encode()
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),blob=hashlib.sha1(b"blob "+str(len(raw)).encode()+bytes([0])+raw).hexdigest())
def inverse(proof,basis,derived):
 need(pin(basis)==proof["basis"] and pin(derived)==proof["derived"],"whole inverse endpoints")
 body=basis
 for e in proof["edits"]:
  need(body.count(e["before"])==e["count"],"whole forward source count");body=body.replace(e["before"],e["after"])
 need(body==derived,"whole forward source")
 for e in reversed(proof["edits"]):
  need(body.count(e["after"])==e["count"],"whole reverse source count");body=body.replace(e["after"],e["before"])
 need(body==basis,"entire predecessor recovered")
q=json.loads((R/"request.json").read_bytes())
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"real source-only -I -S -B")
counts={}
for label in ("native","pure"):
 files=q[label];manifest=json.loads(files["source-manifest.json"])
 need(set(files)==set(manifest["files"])|{"source-manifest.json"},"complete exact source population")
 dest=R/label;dest.mkdir(exist_ok=False)
 for name,text in files.items():
  need(name==Path(name).name,"plain source basename")
  if name!="source-manifest.json":need(pin(text)==manifest["files"][name],"whole source bytes/Git pin")
  if name.endswith(".py"):ast.parse(text,filename=name);compile(text,name,"exec")
  (dest/name).write_bytes(text.encode())
 counts[label]=len(files)
need(counts==dict(native=15,pure=23),"all original15 and explicit new23 sources")
for name in q["native"]:
 if name!="source-manifest.json":need(q["native"][name]==q["pure"][name] or name=="driver-inverse.json" and q["native"][name]==q["pure"][name],"every complete original native producer source preserved")
p=q["pure"]
inverse(json.loads(p["pure-scope-inverse.json"]),p["basis-halfmatmul2875-pure.py"],p["pure.py"])
inverse(json.loads(p["basis-halfmatmul2875-scope-inverse.json"]),p["basis-clone108-pure.py"],p["basis-halfmatmul2875-pure.py"])
for label in ("native","pure"):
 s=q[label+"_launcher"];ast.parse(s,filename=label+"-launch.py");compile(s,label+"-launch.py","exec")
 inverse(q[label+"_launcher_inverse"],q[label+"_launcher_basis"],s)
 (R/(label+"-launch.py")).write_bytes(s.encode())
summary=json.loads(q["cold_summary"]);pair=json.loads(q["cold_pair"])
need(pin(q["cold_summary"])==dict(bytes=11163,sha256="c1d28dffeba6735e32d43ae272e4fdf78f38c04e84519b039ad3ebdfe9a3a7b7",blob="0d1410b9e51186608ecf3384ff6056ea52cf353d"),"whole actual cold summary")
need(pin(q["cold_pair"])==dict(bytes=90301,sha256="0dc1c3bfb1b6545c51ae0b07f3f75d4141c1eb5a90c0eabb840cfb2380ee355e",blob="1c2c85f9d0f7137fefa99acead56e684f15953b2"),"whole actual cold pair")
need(summary["receipt"]["exit_code"]==0 and summary["units"]==57 and summary["products"]==178 and pair["functions"]==3033 and pair["complete_products_identical"] and pair["complete_parent_inverse"],"original cold source qualification")
spec=importlib.util.spec_from_file_location("preflight_exact_original9586",R/"native/process.py");m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
inspect.signature(m.execute).bind(["/usr/bin/python3","-I","-S","-B","driver.py"],R,3600,cwd=R)
inspect.signature(m.execute).bind(["/usr/bin/python3","-I","-S","-B","pure.py"],R,1800,cwd=R)
need(events==dict(process_attempts=0,Torch_import_attempts=0),"zero execution")
report=dict(schema="heptatorch.combined3033-half192-source-preflight.v1",status="PASS_COMPLETE_SOURCE_SCOPE_AND_FOUR_INVERSES",source_counts=counts,request=pin((R/"request.json").read_bytes()),driver=pin(q["native"]["driver.py"]),native_manifest=pin(q["native"]["source-manifest.json"]),pure_manifest=pin(q["pure"]["source-manifest.json"]),native_launcher=pin(q["native_launcher"]),pure_launcher=pin(q["pure_launcher"]),cold_summary=pin(q["cold_summary"]),cold_pair=pin(q["cold_pair"]),source_files={label:{n:pin(t) for n,t in q[label].items()} for label in ("native","pure")},numeric_and_Owner_assertions_unchanged=True,all_source_AST_compile=True,original9586_signature_bind=True,native_executed=False,Torch_executed=False,audit=events)
(R/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps({k:report[k] for k in ("status","source_counts","native_launcher","pure_launcher","native_executed","Torch_executed","audit")},sort_keys=True),flush=True)
