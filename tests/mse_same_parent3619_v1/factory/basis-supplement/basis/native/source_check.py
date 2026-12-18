#!/usr/bin/env python3
"""Check complete public observer inverses, actual image admission and original limits."""
from pathlib import Path
import ast,hashlib,json,sys
HERE=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def inverse(original,derived,record):
 need(pin(original)==record["original"] and pin(derived)==record["derived"],"whole inverse endpoints")
 f=original.decode();r=derived.decode()
 for e in record["changes"]:
  need(f.count(e["before"])==e["count"],"complete forward occurrence");f=f.replace(e["before"],e["after"])
 for e in reversed(record["changes"]):
  need(r.count(e["after"])==e["count"],"complete reverse occurrence");r=r.replace(e["after"],e["before"])
 need(f.encode()==derived and r.encode()==original,"every original source byte restored")
def literal(raw,name):
 for n in ast.parse(raw).body:
  if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in n.targets):return ast.literal_eval(n.value)
 raise ValueError("missing complete literal "+name)
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated source verification")
 files={}
 for p in HERE.iterdir():
  need(p.is_file() and not p.is_symlink() and p.stat().st_nlink==1,"ordinary full package member")
  files[p.name]=p.read_bytes()
 oldraw=files["basis-l1-native-source-manifest.json"]
 need(pin(oldraw)==dict(bytes=1975,sha256="91d8e56113cb6428d35871632ddb7132504b42cd6ce9872ae7155d3dafe89679"),"frozen whole L1 manifest")
 old=json.loads(oldraw)
 for name,want in old["files"].items():need(pin(files["basis-l1-"+name])==want,"complete old source "+name)
 for target,basis,record in (("native.py","basis-native.py","native-inverse.json"),("public_wire.py","basis-public-wire.py","wire-inverse.json"),("run_native.py","basis-run_native.py","control-inverse.json")):
  inverse(files["basis-l1-"+basis],files["basis-l1-"+target],json.loads(files["basis-l1-"+record]))
 proof=json.loads(files["derivation.json"])
 need(proof["original_source_manifest"]==pin(oldraw) and proof["original_files"]==13 and len(proof["derived_files"])==3,"whole preceding source population")
 for r in proof["derived_files"]:
  need(r["basis_file"]=="basis-l1-"+r["name"],"complete inverse binding")
  inverse(files[r["basis_file"]],files[r["name"]],r)
 need(files["public_wire.py"]==files["basis-l1-public_wire.py"] and files["basis-resource.py"]==files["basis-l1-basis-resource.py"],"whole original wire and resource implementations")
 for name in ("BAD","LIMITS","RESOURCE","SUPERVISOR"):
  need(literal(files["run_native.py"],name)==literal(files["basis-l1-run_native.py"],name)==literal(files["basis-l1-basis-run_native.py"],name),"entire original gate "+name)
 for filename in ("native.py","public_wire.py"):
  text=files[filename].decode();tree=ast.parse(text);imports=set()
  for n in ast.walk(tree):
   if isinstance(n,ast.Import):imports.update(a.name.split(".")[0] for a in n.names)
   if isinstance(n,ast.ImportFrom):imports.add((n.module or "").split(".")[0])
  need(not imports.intersection({"ctypes","torch","numpy"}) and not any(s in text for s in ("ptrace","process_vm_readv","/proc/")),"ordinary public protocol only")
 before=json.loads(files["basis-l1-cases.json"]);plan=json.loads(files["cases.json"])
 need(before.pop("schema")=="heptatorch.l1-loss3599.public192-cases.v1" and plan.pop("schema")=="heptatorch.mse-loss3608.public192-cases.v1" and before==plan,"all original cases and policy")
 frames=sum(20 if not(c["input"]["requires"] or c["target"]["requires"]) else 30+7*(int(c["input"]["requires"])+int(c["target"]["requires"])) for c in plan["cases"])
 need(len(plan["cases"])==192 and plan["expected_cycle_count"]==288 and plan["expected_snapshot_count"]==1680 and frames==6624,"entire frozen observation population")
 manifest=json.loads(files["native-source-manifest.json"])
 need(set(files)==set(manifest["files"])|{"native-source-manifest.json"} and len(files)==21,"entire source census")
 for name,want in manifest["files"].items():
  need(pin(files[name])==want,"whole source index identity")
  if name.endswith(".py"):ast.parse(files[name],filename=name)
 need(literal(files["native.py"],"SOURCE")==manifest["source"] and literal(files["native.py"],"NATIVE")==manifest["native"],"exact paired image binding")
 print(json.dumps(dict(status="PASS_COMPLETE_MSE_PUBLIC192_OBSERVER_SOURCE_ONLY",files=len(files),whole_file_inverses=6,
  original_resource_and_process_gates_unchanged=True,whole_public_transport_unchanged=True,cases=192,cycles=288,snapshots=1680,frames=6624,
  manifest=pin(files["native-source-manifest.json"]),native_executed=False,numerical_qualification=False),sort_keys=True))
if __name__=="__main__":main()
