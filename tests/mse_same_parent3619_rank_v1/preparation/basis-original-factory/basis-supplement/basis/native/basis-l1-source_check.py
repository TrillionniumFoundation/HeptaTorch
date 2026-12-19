#!/usr/bin/env python3
"""Check complete new observer source and whole original controller/transport inverses."""
import ast,hashlib,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def literal(path,name):
 tree=ast.parse(path.read_bytes())
 for node in tree.body:
  if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in node.targets):
   return ast.literal_eval(node.value)
 raise ValueError("missing complete original literal "+name)
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated source verifier")
 manifest=json.loads((HERE/"native-source-manifest.json").read_bytes())
 need(set(manifest["files"])|{"native-source-manifest.json"}=={p.name for p in HERE.iterdir()},"entire frozen package")
 for name,want in manifest["files"].items():
  path=HERE/name;raw=path.read_bytes()
  need(path.stat().st_nlink==1 and not path.is_symlink() and pin(raw)==want,"complete ordinary source identity")
  if path.suffix==".py":ast.parse(raw,filename=str(path))
 records=[]
 for target,basis,record in (("native.py","basis-native.py","native-inverse.json"),("public_wire.py","basis-public-wire.py","wire-inverse.json"),("run_native.py","basis-run_native.py","control-inverse.json")):
  before=(HERE/basis).read_bytes();after=(HERE/target).read_bytes();rule=json.loads((HERE/record).read_bytes())
  need(pin(before)==rule["original"] and pin(after)==rule["derived"],"entire original and derived source identities")
  f=before.decode();r=after.decode()
  for e in rule["changes"]:
   need(f.count(e["before"])==e["count"],"unique complete forward edit")
   f=f.replace(e["before"],e["after"])
  for e in reversed(rule["changes"]):
   need(r.count(e["after"])==e["count"],"unique complete inverse edit")
   r=r.replace(e["after"],e["before"])
  need(f.encode()==after and r.encode()==before,"every original source byte recovered")
  records.append(dict(target=target,original=pin(before),derived=pin(after),whole_original_inverse=True))
 for name in ("BAD","LIMITS","RESOURCE","SUPERVISOR"):
  need(literal(HERE/"run_native.py",name)==literal(HERE/"basis-run_native.py",name),"unchanged complete original "+name)
 plan=json.loads((HERE/"cases.json").read_bytes())
 frames=sum(20 if not(c["input"]["requires"] or c["target"]["requires"]) else 30+7*(int(c["input"]["requires"])+int(c["target"]["requires"])) for c in plan["cases"])
 need(len(plan["cases"])==192 and plan["expected_cycle_count"]==288 and plan["expected_snapshot_count"]==1680 and frames==6624,"full predeclared observation population")
 need(literal(HERE/"native.py","SOURCE")==manifest["source"] and literal(HERE/"native.py","NATIVE")==manifest["native"],"exact actual paired image")
 for name in ("native.py","public_wire.py"):
  text=(HERE/name).read_text();tree=ast.parse(text)
  imports=set()
  for node in ast.walk(tree):
   if isinstance(node,ast.Import):imports.update(a.name.split(".")[0] for a in node.names)
   if isinstance(node,ast.ImportFrom):imports.add((node.module or "").split(".")[0])
  need(not imports.intersection({"ctypes","torch","numpy"}) and not any(s in text for s in ("ptrace","process_vm_readv","/proc/")),"ordinary public protocol only")
 print(json.dumps(dict(status="PASS_COMPLETE_L1_PUBLIC192_OBSERVER_SOURCE",files=len(manifest["files"])+1,whole_inverses=records,cases=192,cycles=288,snapshots=1680,frames=6624,original_resource_and_process_gates_unchanged=True)),flush=True)
if __name__=="__main__":main()
