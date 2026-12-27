#!/usr/bin/env python3
"""Create an isolated canonical client overlay and run dispatch-only controls."""
import argparse,hashlib,importlib.util,json,os,pathlib,sys,traceback
HERE=pathlib.Path(__file__).resolve().parent
DEPENDENCIES=json.loads("{\"PATCH_SPEC.json\":{\"bytes\":4457,\"sha256\":\"c51782a65a0d9aff4f6549df151bd23766c51dcb41e36b0a3a2f2377596054a1\"},\"source/canonical_tensor.before.py\":{\"bytes\":136789,\"sha256\":\"f658ddd0cad06fc924f87d41f4ac8591a3abc9d150308c081c5e0d0620ae0e2c\"},\"source/canonical_tensor.after.py\":{\"bytes\":136789,\"sha256\":\"2cfa771da94ec55f34e68c15f405d3af355a954860e3f0be595cb83f92215d16\"},\"source/matching_tensor.py\":{\"bytes\":188927,\"sha256\":\"00b69d5e0d4f3d57537eff75857c7075bb783aa2de9906b3f33f8baa494f5618\"},\"source/Tensor_permute.before.py\":{\"bytes\":1170,\"sha256\":\"7ec7fa743fb9af3b5f865a9174a369a5918b36e1f416817b2fd47957b425a5a7\"},\"source/Tensor_permute.after.py\":{\"bytes\":1170,\"sha256\":\"57b58d8e3c304b5f5656615285190f5a1acbdc13392f26f03c46490b5ed9decb\"},\"evidence/PARENT_SOURCE_INDEX.json\":{\"bytes\":38749,\"sha256\":\"5c2bd197588ef0cd488e43ce656d9ad948355da3f8ba02380eeb9f514912829c\"},\"evidence/HELPERS.json\":{\"bytes\":8057,\"sha256\":\"a5509826c483cbd2b1dcfad2bb86f4b89894153bcc2e4c5034f8c0d03dcdbb8c\"},\"reference/PLAN.json\":{\"bytes\":18533,\"sha256\":\"4f3c15eb8a5930efb98457bdc1049bd5ed3368c8e67a38fae1ee47f6d4b64f6d\"},\"reference/CONTROLLER.py\":{\"bytes\":6959,\"sha256\":\"d70a498b37cd954dc2026f0528fe2165c6303cb37fadc7ea4367f6e623195cc7\"},\"reference/OBSERVATIONS.json\":{\"bytes\":114921,\"sha256\":\"9c212781a2e95d4e229b212655f315ee13ef3298421eee1d45fb7e25a0fd5748\"},\"reference/REPORT.json\":{\"bytes\":8761,\"sha256\":\"1224432eaa2a00869c7830b910b807f143c052b81144c94c7a29015909cd3843\"},\"reference/FROZEN58_CONSUMER_REQUEST.json\":{\"bytes\":42498,\"sha256\":\"7d2980def13f39a8608667e63b4a581b88ca855abaf0d78ce2312cfc2fbaa2c5\"},\"reference/OBSERVATIONS.archive.b64\":{\"bytes\":3796,\"sha256\":\"5ecd81b461442cf2ff709caa5935b98f29b42d15fead89a20fdc1840ae717dff\"},\"TRANSFORM.py\":{\"bytes\":3409,\"sha256\":\"cc258c346f9b2f85a8848928c8c9e372ddfe459e332b7393b1fa37f73d59a482\"},\"DISPATCH_CONTROLS.py\":{\"bytes\":11272,\"sha256\":\"089b7d37146142552bf086b5cdbc1e54ed6ef0117b6d1392032244d3f92aec7d\"}}")
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return{"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def encode(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,expected):
 st=path.lstat();need(path.is_file()and not path.is_symlink()and st.st_nlink==1,"regular complete input "+str(path))
 raw=path.read_bytes();need(pin(raw)=={k:expected[k]for k in("bytes","sha256")},"whole input "+str(path));return raw
def load(name):
 p=HERE/(name+".py");sp=importlib.util.spec_from_file_location("canonical_raw_axes_"+name,p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"use -I -S -B without -O")
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--base-assembly",type=pathlib.Path,required=True);p.add_argument("--output",type=pathlib.Path,required=True);a=p.parse_args()
 base=a.base_assembly.resolve();out=a.output.resolve()
 need(not out.exists()and out!=base and base not in out.parents,"fresh output outside fixed base assembly")
 raw={name:read(HERE/name,expected)for name,expected in DEPENDENCIES.items()}
 spec=json.loads(raw["PATCH_SPEC.json"]);I=json.loads(raw["evidence/PARENT_SOURCE_INDEX.json"])
 need(pin(raw["evidence/PARENT_SOURCE_INDEX.json"])=={k:spec["parent_index"][k]for k in("bytes","sha256")},"complete fixed parent index")
 need(len(I["source82"])==82 and len(I["client14"])==len(I["canonical_client14"])==14,"full fixed parent membership")
 # This client-only entry reads all28 client files, but it does not revalidate HIA source82 or execute a source gate.
 groups={}
 for role,folder in (("client14","client14"),("canonical_client14","canonical-client14")):
  root=base/folder;expected=I[role]
  actual={x.relative_to(root).as_posix()for x in root.rglob("*")if x.is_file()}
  need(actual==set(expected),"exact client14 membership "+role)
  groups[role]={name:read(root/name,e)for name,e in expected.items()}
 T=load("TRANSFORM");C=load("DISPATCH_CONTROLS")
 before=groups["canonical_client14"]["heptatorch/_tensor.py"];matching=groups["client14"]["heptatorch/_tensor.py"]
 after=T.forward(before,spec)
 need(before==raw["source/canonical_tensor.before.py"] and after==raw["source/canonical_tensor.after.py"] and matching==raw["source/matching_tensor.py"],"complete client endpoints")
 proof=T.verify(before,after,matching,spec)
 need(T.inverse(after,spec)==before,"entire canonical inverse")
 def audit(event,args):
  if event=="subprocess.Popen"or event in("os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):
   raise RuntimeError("dispatch-only control forbids child processes and network")
 sys.addaudithook(audit)
 reference_inputs={"plan_raw":raw["reference/PLAN.json"],"observations_raw":raw["reference/OBSERVATIONS.json"],"report_raw":raw["reference/REPORT.json"],"consumer_raw":raw["reference/FROZEN58_CONSUMER_REQUEST.json"],"archive":raw["reference/OBSERVATIONS.archive.b64"]}
 controls=C.verify(before,after,matching,{"canonical":groups["canonical_client14"]["heptatorch/_native.py"],"matching":groups["client14"]["heptatorch/_native.py"]},json.loads(raw["evidence/HELPERS.json"]),reference_inputs,spec)
 out.mkdir(parents=True,exist_ok=False)
 def put(name,b):
  if not isinstance(b,bytes):b=encode(b)
  path=out/name;path.parent.mkdir(parents=True,exist_ok=True)
  with path.open("xb")as f:f.write(b)
  need(path.read_bytes()==b,"complete new output")
  return{"path":str(path),**pin(b)}
 before_index={};after_index={};inverse={}
 for role,folder in (("client14","client14"),("canonical_client14","canonical-client14")):
  before_index[role]={};after_index[role]={};inverse[role]={}
  for name,b in groups[role].items():
   new=after if role=="canonical_client14"and name=="heptatorch/_tensor.py"else b
   pnew=put("candidate/"+folder+"/"+name,new)
   before_index[role][name]={"path":str(base/folder/name),**pin(b)};after_index[role][name]=pnew
   inverse[role][name]={"before":pin(b),"after":pin(new),"before_utf8":b.decode(),"after_utf8":new.decode()if new!=b else None,"unchanged":new==b}
 changed=[(r,n)for r in groups for n in groups[r]if before_index[r][n]["sha256"]!=after_index[r][n]["sha256"]]
 need(changed==[("canonical_client14","heptatorch/_tensor.py")],"exact one of28 changed")
 for role in groups:
  for name,b in groups[role].items():
   endpoint=out/"candidate"/("client14"if role=="client14"else"canonical-client14")/name
   new=read(endpoint,after_index[role][name])
   restored=T.inverse(new,spec)if(role,name)in changed else new
   need(restored==b,"full client28 inverse")
 ip=put("COMPLETE_CLIENT28_INVERSE.json",{"schema":"r47.canonical-permute.complete-client28-inverse.v1","roles":inverse})
 pp=put("SOURCE_PROOF.json",proof);cp=put("DISPATCH_CONTROLS.json",controls)
 ci=put("CLIENT28_INDEX.json",{"schema":"r47.canonical-permute.client28-index.v1","parent_index":spec["parent_index"],**after_index,"source82_modified":False,"source82_revalidated":False,"native_executed":False})
 R={"schema":"r47.canonical-permute.raw-axis-overlay-report.v1","status":"PASS_ISOLATED_CLIENT28_INVERSE_AND_DISPATCH_ONLY","parent_index":spec["parent_index"],"input_assembly":str(base),"before":before_index,"after":after_index,"changed":changed,"source_proof":pp,"controls":cp,"client_index":ci,"complete_inverse":ip,"counts":controls["counts"],"reference_frozen58":spec["reference"],"reference_rerun":False,"source_gate_executed":False,"native_executed":False,"source82_read_or_modified":False,"original318_passes_added":0,"original3043_passes_added":0,"python":{"executable":str(pathlib.Path(sys.executable).resolve()),"version":sys.version},"dependencies":DEPENDENCIES}
 for role,folder in (("client14","client14"),("canonical_client14","canonical-client14")):
  for name,b in groups[role].items():need(read(base/folder/name,I[role][name])==b,"unchanged complete base clients")
 for name,e in DEPENDENCIES.items():need(read(HERE/name,e)==raw[name],"immutable package dependency")
 rp=put("REPORT.json",R);put("HANDOFF.json",{"schema":"r47.canonical-permute.raw-axis-overlay-handoff.v1","status":R["status"],"report":rp,"client_index":ci,"complete_inverse":ip,"source_proof":pp,"controls":cp,"counts":R["counts"],"parent_index":spec["parent_index"],"source_gate_executed":False,"native_executed":False})
 print(json.dumps({"status":R["status"],"report":rp,"counts":R["counts"]},sort_keys=True),flush=True)
if __name__=="__main__":main()
